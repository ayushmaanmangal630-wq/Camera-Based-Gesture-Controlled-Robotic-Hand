#!/usr/bin/env python3

"""
============================================================
PROSTHETIC ARM
MediaPipe + OpenCV + ESP32 Wi-Fi
============================================================

ESP32 Wi-Fi:

    SSID:     Prosthetic_Arm
    Password: 12345678
    IP:       192.168.4.1

ESP32 HTTP command:

    /set?t=THUMB&i=INDEX&m=MIDDLE&r=RING&l=LITTLE

Example:

    /set?t=90&i=45&m=60&r=70&l=30


HAND CONTROLS:

    O = Record current hand as OPEN
    F = Record current hand as CLOSED
    R = Reset calibration
    Q = Quit


SERVO MAPPING:

    Thumb  -> GPIO 22
    Index  -> GPIO 18
    Middle -> GPIO 21
    Ring   -> GPIO 23
    Little -> GPIO 19


SERVO ANGLES:

    0 degrees   = OPEN
    180 degrees = CLOSED

============================================================
"""

# ============================================================
# IMPORTS
# ============================================================

import json
import time
import urllib.request
import urllib.parse
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from mediapipe.tasks.python import vision


# ============================================================
# ESP32 SETTINGS
# ============================================================

ESP32_IP = "192.168.4.1"

ESP32_URL = f"http://{ESP32_IP}/set"

ESP32_TIMEOUT = 0.15

ESP32_UPDATE_RATE = 25

ESP32_UPDATE_INTERVAL = 1.0 / ESP32_UPDATE_RATE


# ============================================================
# MEDIAPIPE MODEL
# ============================================================

MODEL_PATH = Path("hand_landmarker.task")

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/latest/"
    "hand_landmarker.task"
)


# ============================================================
# CALIBRATION FILE
# ============================================================

CALIBRATION_FILE = Path("calibration.json")


# ============================================================
# SERVO SETTINGS
# ============================================================

SERVO_OPEN = 0

SERVO_CLOSED = 180


# ============================================================
# SAFETY SETTINGS
# ============================================================

# If hand disappears:
# send all servos to this angle.

NO_HAND_ANGLE = 0


# ============================================================
# SMOOTHING
# ============================================================

SMOOTHING_ALPHA = 0.25

DEADBAND = 1.0

LOST_HAND_TIMEOUT = 0.5


# ============================================================
# MEDIAPIPE CONFIDENCE
# ============================================================

HAND_DETECTION_CONFIDENCE = 0.6

HAND_PRESENCE_CONFIDENCE = 0.6

HAND_TRACKING_CONFIDENCE = 0.6


# ============================================================
# CHANNELS
# ============================================================

CHANNELS = [
    "index",
    "middle",
    "ring",
    "little",
    "thumb",
]


# ============================================================
# DEFAULT CALIBRATION
# ============================================================

DEFAULT_CALIBRATION = {

    "open": {

        "index": 175.0,

        "middle": 172.0,

        "ring": 172.0,

        "little": 178.0,

        "thumb": 0.63,
    },

    "closed": {

        "index": 36.0,

        "middle": 36.0,

        "ring": 36.0,

        "little": 18.0,

        "thumb": 0.27,
    },
}


# ============================================================
# FINGER LANDMARKS
# ============================================================

# MCP, PIP, DIP

FINGERS = {

    "index": (5, 6, 7),

    "middle": (9, 10, 11),

    "ring": (13, 14, 15),

    "little": (17, 18, 19),
}


# ============================================================
# HAND CONNECTIONS
# ============================================================

HAND_CONNECTIONS = [

    (0, 1),
    (1, 2),
    (2, 3),
    (3, 4),

    (0, 5),
    (5, 6),
    (6, 7),
    (7, 8),

    (5, 9),
    (9, 10),
    (10, 11),
    (11, 12),

    (9, 13),
    (13, 14),
    (14, 15),
    (15, 16),

    (13, 17),
    (17, 18),
    (18, 19),
    (19, 20),

    (0, 17),
]


# ============================================================
# DOWNLOAD MEDIAPIPE MODEL
# ============================================================

def ensure_model():

    if MODEL_PATH.exists():

        print(
            f"Using model: {MODEL_PATH}"
        )

        return True

    print()
    print("MediaPipe model not found.")
    print("Downloading hand_landmarker.task...")
    print()

    try:

        urllib.request.urlretrieve(
            MODEL_URL,
            MODEL_PATH,
        )

        print("Model downloaded successfully.")

        return True

    except Exception as error:

        print()
        print("ERROR: Could not download MediaPipe model.")
        print(error)
        print()
        print(
            "Download this file manually and place it "
            "beside prostheticarm.py:"
        )
        print(MODEL_URL)

        return False


# ============================================================
# GEOMETRY
# ============================================================

def to_array(landmarks):

    return np.array(
        [
            [
                point.x,
                point.y,
                point.z
            ]

            for point in landmarks
        ],

        dtype=np.float64,
    )


def angle_deg(a, b, c):

    ba = a - b

    bc = c - b

    norm_ba = np.linalg.norm(ba)

    norm_bc = np.linalg.norm(bc)

    denominator = (
        norm_ba *
        norm_bc
    )

    if denominator < 1e-9:

        return 0.0

    cosine = (
        np.dot(ba, bc)
        /
        denominator
    )

    cosine = np.clip(
        cosine,
        -1.0,
        1.0,
    )

    return float(
        np.degrees(
            np.arccos(cosine)
        )
    )


# ============================================================
# EXTRACT HAND FEATURES
# ============================================================

def extract_features(points):

    raw = {}

    # --------------------------------------------------------
    # INDEX / MIDDLE / RING / LITTLE
    # --------------------------------------------------------

    for name, (mcp, pip, dip) in FINGERS.items():

        raw[name] = angle_deg(
            points[mcp],
            points[pip],
            points[dip],
        )

    # --------------------------------------------------------
    # PALM CENTER
    # --------------------------------------------------------

    palm_center = points[
        [5, 9, 13, 17]
    ].mean(axis=0)

    # --------------------------------------------------------
    # HAND SIZE
    # --------------------------------------------------------

    hand_size = np.linalg.norm(
        points[0] - points[9]
    )

    # --------------------------------------------------------
    # THUMB
    # --------------------------------------------------------

    if hand_size > 1e-9:

        thumb_ratio = (
            np.linalg.norm(
                points[4] - palm_center
            )
            /
            hand_size
        )

    else:

        thumb_ratio = 0.0

    raw["thumb"] = float(
        thumb_ratio
    )

    # Informational thumb flexion
    raw["thumb_flex"] = angle_deg(
        points[2],
        points[3],
        points[4],
    )

    return raw


# ============================================================
# CALIBRATION
# ============================================================

class Calibration:

    def __init__(self):

        self.data = json.loads(
            json.dumps(
                DEFAULT_CALIBRATION
            )
        )

        self.load()

    def load(self):

        if not CALIBRATION_FILE.exists():

            print(
                "Using default calibration."
            )

            return

        try:

            data = json.loads(
                CALIBRATION_FILE.read_text()
            )

            for state in [
                "open",
                "closed"
            ]:

                if state in data:

                    self.data[state].update(
                        data[state]
                    )

            print(
                "Calibration loaded from "
                f"{CALIBRATION_FILE}"
            )

        except Exception as error:

            print(
                "WARNING: Calibration file "
                "could not be loaded."
            )

            print(error)

            print(
                "Using default calibration."
            )

    def save(self):

        CALIBRATION_FILE.write_text(
            json.dumps(
                self.data,
                indent=4,
            )
        )

    def record(
        self,
        state,
        raw,
    ):

        for channel in CHANNELS:

            self.data[state][channel] = round(
                raw[channel],
                4,
            )

        self.save()

        print()
        print(
            f"{state.upper()} calibration saved."
        )

        print(
            json.dumps(
                self.data,
                indent=4,
            )
        )

    def reset(self):

        self.data = json.loads(
            json.dumps(
                DEFAULT_CALIBRATION
            )
        )

        if CALIBRATION_FILE.exists():

            try:

                CALIBRATION_FILE.unlink()

            except Exception:

                pass

        print()
        print(
            "Calibration reset to defaults."
        )

    def percentage(
        self,
        channel,
        value,
    ):

        open_value = (
            self.data["open"][channel]
        )

        closed_value = (
            self.data["closed"][channel]
        )

        difference = (
            open_value -
            closed_value
        )

        if abs(difference) < 1e-9:

            return 0.0

        percentage = (
            (open_value - value)
            /
            difference
        ) * 100.0

        return float(
            np.clip(
                percentage,
                0.0,
                100.0,
            )
        )


# ============================================================
# SMOOTHER
# ============================================================

class Smoother:

    def __init__(
        self,
        alpha=SMOOTHING_ALPHA,
        deadband=DEADBAND,
    ):

        self.alpha = alpha

        self.deadband = deadband

        self.values = {}

    def update(
        self,
        name,
        value,
    ):

        previous = self.values.get(
            name
        )

        if previous is None:

            self.values[name] = value

            return value

        smoothed = (
            previous
            +
            self.alpha *
            (value - previous)
        )

        if abs(
            smoothed - previous
        ) >= self.deadband:

            self.values[name] = smoothed

        return self.values[name]

    def reset(self):

        self.values.clear()


# ============================================================
# PERCENTAGE → SERVO ANGLE
# ============================================================

def percentage_to_servo(
    percentage
):

    percentage = np.clip(
        percentage,
        0,
        100,
    )

    angle = np.interp(
        percentage,
        [0, 100],
        [SERVO_OPEN, SERVO_CLOSED],
    )

    return int(
        round(angle)
    )


# ============================================================
# ESP32 WI-FI CONTROLLER
# ============================================================

class ESP32Controller:

    def __init__(
        self,
        ip,
    ):

        self.ip = ip

        self.last_send = 0.0

        self.connected = False

        print()
        print(
            "ESP32 target:"
        )

        print(
            f"http://{self.ip}"
        )

    def send(
        self,
        angles,
        force=False,
    ):

        now = time.monotonic()

        # ----------------------------------------------------
        # Limit update rate
        # ----------------------------------------------------

        if not force:

            if (
                now - self.last_send
                <
                ESP32_UPDATE_INTERVAL
            ):

                return

        self.last_send = now

        # ----------------------------------------------------
        # IMPORTANT:
        #
        # Python order:
        #
        # [index, middle, ring, little, thumb]
        #
        # ESP32 expects:
        #
        # t = thumb
        # i = index
        # m = middle
        # r = ring
        # l = little
        # ----------------------------------------------------

        index = int(
            np.clip(
                angles[0],
                0,
                180,
            )
        )

        middle = int(
            np.clip(
                angles[1],
                0,
                180,
            )
        )

        ring = int(
            np.clip(
                angles[2],
                0,
                180,
            )
        )

        little = int(
            np.clip(
                angles[3],
                0,
                180,
            )
        )

        thumb = int(
            np.clip(
                angles[4],
                0,
                180,
            )
        )

        # ----------------------------------------------------
        # Build URL
        # ----------------------------------------------------

        parameters = {

            "t": thumb,

            "i": index,

            "m": middle,

            "r": ring,

            "p": little,
        }

        query = urllib.parse.urlencode(
            parameters
        )

        url = (
            f"http://{self.ip}/set?"
            f"{query}"
        )

        try:

            request = urllib.request.Request(
                url,
                method="GET",
            )

            with urllib.request.urlopen(
                request,
                timeout=ESP32_TIMEOUT,
            ) as response:

                response.read()

            if not self.connected:

                self.connected = True

                print(
                    "ESP32 CONNECTED!"
                )

        except Exception as error:

            if self.connected:

                print(
                    "ESP32 connection lost."
                )

                print(error)

            self.connected = False


# ============================================================
# DRAW HAND
# ============================================================

def draw_hand(
    frame,
    landmarks,
):

    height, width = frame.shape[:2]

    points = []

    for landmark in landmarks:

        x = int(
            landmark.x *
            width
        )

        y = int(
            landmark.y *
            height
        )

        points.append(
            (x, y)
        )

    # Connections

    for start, end in HAND_CONNECTIONS:

        cv2.line(
            frame,
            points[start],
            points[end],
            (0, 255, 0),
            2,
        )

    # Points

    for point in points:

        cv2.circle(
            frame,
            point,
            4,
            (0, 255, 255),
            -1,
        )


# ============================================================
# DRAW INFORMATION
# ============================================================

def draw_information(
    frame,
    raw,
    percentages,
    servo_angles,
    esp32_connected,
):

    lines = [

        (
            f"INDEX  "
            f"{raw['index']:6.1f} deg  "
            f"{percentages['index']:5.1f}%  "
            f"SERVO {servo_angles[0]:3d}"
        ),

        (
            f"MIDDLE "
            f"{raw['middle']:6.1f} deg  "
            f"{percentages['middle']:5.1f}%  "
            f"SERVO {servo_angles[1]:3d}"
        ),

        (
            f"RING   "
            f"{raw['ring']:6.1f} deg  "
            f"{percentages['ring']:5.1f}%  "
            f"SERVO {servo_angles[2]:3d}"
        ),

        (
            f"LITTLE "
            f"{raw['little']:6.1f} deg  "
            f"{percentages['little']:5.1f}%  "
            f"SERVO {servo_angles[3]:3d}"
        ),

        (
            f"THUMB  "
            f"{raw['thumb']:.3f}     "
            f"{percentages['thumb']:5.1f}%  "
            f"SERVO {servo_angles[4]:3d}"
        ),
    ]

    y = 30

    for line in lines:

        cv2.putText(
            frame,
            line,
            (15, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 0),
            2,
        )

        y += 30

    # ESP32 status

    if esp32_connected:

        status = "ESP32: CONNECTED"

        color = (0, 255, 0)

    else:

        status = "ESP32: NOT CONNECTED"

        color = (0, 0, 255)

    cv2.putText(
        frame,
        status,
        (15, y + 5),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        color,
        2,
    )


# ============================================================
# CREATE MEDIAPIPE DETECTOR
# ============================================================

def create_detector():

    base_options = mp.tasks.BaseOptions(
        model_asset_path=str(
            MODEL_PATH
        )
    )

    options = (
        vision.HandLandmarkerOptions(

            base_options=base_options,

            running_mode=(
                vision.RunningMode.VIDEO
            ),

            num_hands=1,

            min_hand_detection_confidence=(
                HAND_DETECTION_CONFIDENCE
            ),

            min_hand_presence_confidence=(
                HAND_PRESENCE_CONFIDENCE
            ),

            min_tracking_confidence=(
                HAND_TRACKING_CONFIDENCE
            ),
        )
    )

    detector = (
        vision.HandLandmarker
        .create_from_options(
            options
        )
    )

    return detector


# ============================================================
# MAIN
# ============================================================

def main():

    print()
    print("=" * 65)
    print("PROSTHETIC ARM CONTROLLER")
    print("=" * 65)

    print()
    print("1. Connect PC to Wi-Fi:")
    print()
    print("   SSID     : Prosthetic_Arm")
    print("   Password : 12345678")
    print()

    print("2. ESP32 IP:")
    print()
    print("   192.168.4.1")
    print()

    print("=" * 65)
    print()

    # --------------------------------------------------------
    # Check MediaPipe model
    # --------------------------------------------------------

    if not ensure_model():

        return

    # --------------------------------------------------------
    # Create detector
    # --------------------------------------------------------

    try:

        detector = create_detector()

    except Exception as error:

        print()
        print(
            "ERROR: Could not create MediaPipe detector."
        )

        print(error)

        return

    # --------------------------------------------------------
    # Calibration
    # --------------------------------------------------------

    calibration = Calibration()

    # --------------------------------------------------------
    # Smoother
    # --------------------------------------------------------

    smoother = Smoother()

    # --------------------------------------------------------
    # ESP32
    # --------------------------------------------------------

    esp32 = ESP32Controller(
        ESP32_IP
    )

    # --------------------------------------------------------
    # Camera
    # --------------------------------------------------------

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():

        print()
        print(
            "ERROR: Camera could not be opened."
        )

        detector.close()

        return

    # Optional resolution

    camera.set(
        cv2.CAP_PROP_FRAME_WIDTH,
        1280,
    )

    camera.set(
        cv2.CAP_PROP_FRAME_HEIGHT,
        720,
    )

    # --------------------------------------------------------
    # Runtime
    # --------------------------------------------------------

    last_raw = None

    last_seen = 0.0

    start_time = time.monotonic()

    previous_time = time.monotonic()

    fps = 0.0

    # ========================================================
    # LOOP
    # ========================================================

    try:

        while True:

            success, frame = camera.read()

            if not success:

                print(
                    "ERROR: Could not read camera."
                )

                break

            # ------------------------------------------------
            # Mirror image
            # ------------------------------------------------

            frame = cv2.flip(
                frame,
                1,
            )

            # ------------------------------------------------
            # BGR → RGB
            # ------------------------------------------------

            rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB,
            )

            # ------------------------------------------------
            # MediaPipe image
            # ------------------------------------------------

            mp_image = mp.Image(
                image_format=(
                    mp.ImageFormat.SRGB
                ),
                data=rgb,
            )

            # ------------------------------------------------
            # Timestamp
            # ------------------------------------------------

            timestamp_ms = int(
                (
                    time.monotonic()
                    -
                    start_time
                )
                * 1000
            )

            # ------------------------------------------------
            # Detect hand
            # ------------------------------------------------

            result = detector.detect_for_video(
                mp_image,
                timestamp_ms,
            )

            # ------------------------------------------------
            # FPS
            # ------------------------------------------------

            now = time.monotonic()

            dt = (
                now -
                previous_time
            )

            previous_time = now

            if dt > 0:

                current_fps = 1.0 / dt

                fps = (
                    0.9 * fps
                    +
                    0.1 * current_fps
                )

            # =================================================
            # HAND DETECTED
            # =================================================

            if result.hand_landmarks:

                hand = (
                    result.hand_landmarks[0]
                )

                last_seen = now

                # ---------------------------------------------
                # Convert landmarks
                # ---------------------------------------------

                points = to_array(
                    hand
                )

                # ---------------------------------------------
                # Extract features
                # ---------------------------------------------

                raw = extract_features(
                    points
                )

                last_raw = raw

                # ---------------------------------------------
                # Calculate percentages
                # ---------------------------------------------

                percentages = {}

                for channel in CHANNELS:

                    percentage = (
                        calibration.percentage(
                            channel,
                            raw[channel],
                        )
                    )

                    percentages[channel] = (
                        smoother.update(
                            channel,
                            percentage,
                        )
                    )

                # ---------------------------------------------
                # Convert percentages to servos
                # ---------------------------------------------

                servo_angles = [

                    # INDEX
                    percentage_to_servo(
                        percentages["index"]
                    ),

                    # MIDDLE
                    percentage_to_servo(
                        percentages["middle"]
                    ),

                    # RING
                    percentage_to_servo(
                        percentages["ring"]
                    ),

                    # LITTLE
                    percentage_to_servo(
                        percentages["little"]
                    ),

                    # THUMB
                    percentage_to_servo(
                        percentages["thumb"]
                    ),
                ]

                # ---------------------------------------------
                # Send to ESP32
                # ---------------------------------------------

                esp32.send(
                    servo_angles
                )

                # ---------------------------------------------
                # Draw hand
                # ---------------------------------------------

                draw_hand(
                    frame,
                    hand,
                )

                # ---------------------------------------------
                # Information
                # ---------------------------------------------

                draw_information(
                    frame,
                    raw,
                    percentages,
                    servo_angles,
                    esp32.connected,
                )

            # =================================================
            # NO HAND
            # =================================================

            else:

                if (
                    now -
                    last_seen
                    >
                    LOST_HAND_TIMEOUT
                ):

                    cv2.putText(
                        frame,
                        "NO HAND DETECTED",
                        (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 0, 255),
                        2,
                    )

                    # -----------------------------------------
                    # Safety position
                    # -----------------------------------------

                    esp32.send(
                        [
                            NO_HAND_ANGLE,
                            NO_HAND_ANGLE,
                            NO_HAND_ANGLE,
                            NO_HAND_ANGLE,
                            NO_HAND_ANGLE,
                        ],
                        force=True,
                    )

            # ------------------------------------------------
            # FPS
            # ------------------------------------------------

            cv2.putText(
                frame,
                f"FPS: {fps:.1f}",
                (
                    15,
                    frame.shape[0] - 20
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2,
            )

            # ------------------------------------------------
            # Controls
            # ------------------------------------------------

            cv2.putText(
                frame,
                "O: OPEN   F: CLOSED   R: RESET   Q: QUIT",
                (
                    15,
                    frame.shape[0] - 50
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2,
            )

            # ------------------------------------------------
            # Show
            # ------------------------------------------------

            cv2.imshow(
                "PROSTHETIC ARM - MediaPipe + ESP32",
                frame,
            )

            # ------------------------------------------------
            # Keyboard
            # ------------------------------------------------

            key = (
                cv2.waitKey(1)
                &
                0xFF
            )

            # =================================================
            # QUIT
            # =================================================

            if key == ord("q"):

                break

            # =================================================
            # OPEN CALIBRATION
            # =================================================

            elif key == ord("o"):

                if last_raw is None:

                    print()
                    print(
                        "Cannot calibrate OPEN."
                    )

                    print(
                        "No hand detected."
                    )

                else:

                    calibration.record(
                        "open",
                        last_raw,
                    )

                    smoother.reset()

            # =================================================
            # CLOSED CALIBRATION
            # =================================================

            elif key == ord("f"):

                if last_raw is None:

                    print()
                    print(
                        "Cannot calibrate CLOSED."
                    )

                    print(
                        "No hand detected."
                    )

                else:

                    calibration.record(
                        "closed",
                        last_raw,
                    )

                    smoother.reset()

            # =================================================
            # RESET
            # =================================================

            elif key == ord("r"):

                calibration.reset()

                smoother.reset()

    except KeyboardInterrupt:

        print()
        print(
            "Program interrupted."
        )

    finally:

        camera.release()

        detector.close()

        cv2.destroyAllWindows()

        print()
        print(
            "Program stopped."
        )


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    main()