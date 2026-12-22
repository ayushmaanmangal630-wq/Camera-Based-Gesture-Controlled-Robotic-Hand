# Camera-Based Gesture-Controlled Robotic Hand

ESP32-based five-servo robotic hand with camera-based hand tracking from a computer and a manual control webpage served by the ESP32.

## Repository layout

- `firmware/ESP32_Robotic_Hand/ESP32_Robotic_Hand.ino` — ESP32 firmware and manual web UI
- `software/python_gesture_control/gesture_control.py` — OpenCV + MediaPipe gesture tracking
- `software/python_gesture_control/requirements.txt` — Python dependencies

## Hardware described by the supplied firmware

- ESP32 development board
- Five servo motors (you reported using MG996R)
- External regulated servo supply rated for the motors
- Common ground between ESP32 and servo supply
- Camera connected to the computer running the Python application

### ESP32 pin mapping in the supplied firmware

| Finger | ESP32 GPIO |
|---|---:|
| Thumb | 22 |
| Index | 18 |
| Middle | 21 |
| Ring | 23 |
| Little finger | 19 |

Verify this against your actual wiring before powering the servos.

## Upload ESP32 firmware

1. Install Arduino IDE and the ESP32 board package.
2. Install the `ESP32Servo` library. `WiFi.h` and `WebServer.h` come with the ESP32 Arduino core.
3. Open `firmware/ESP32_Robotic_Hand/ESP32_Robotic_Hand.ino`, select your board and port, and upload.
4. Open Serial Monitor at 115200 baud. The firmware starts a Wi-Fi access point named `Prosthetic_Arm`.
5. Connect your computer to that network and open `http://192.168.4.1/` for manual slider control.

The sketch currently uses a development Wi-Fi password. Change it before any use outside a controlled demonstration.

## Run camera gesture control

Use Python 3.10 or 3.11. From `software/python_gesture_control/`, create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python gesture_control.py
```

The program uses the default computer camera (`cv2.VideoCapture(0)`) and sends commands to `192.168.4.1`. Keep the computer connected to the ESP32 access point. The MediaPipe hand-landmarker model is downloaded by the program if it is not present locally; first run may require internet access.

## Communication

The Python application detects hand landmarks using MediaPipe and OpenCV, converts finger positions into servo angles, and sends HTTP GET requests to the ESP32 `/set` endpoint. The ESP32 also serves a manual slider webpage. The little-finger parameter is `p` in both programs; this repository aligns the Python request with the firmware, correcting the mismatch found in the uploaded sources.

## Safety and calibration

- Do not power MG996R servos from the ESP32 5 V pin. Use a separate, adequately rated regulated supply.
- Connect the servo supply ground and ESP32 ground together.
- Test one servo at a time with the mechanism unloaded.
- Verify safe mechanical travel before attaching linkages; 0–180 degrees may not be safe for your mechanism.
- Keep fingers clear of pinch points and disconnect servo power before changing wiring.

## Verification status and limitations

This is an organised package of the supplied source files, with the little-finger HTTP parameter aligned between Python and ESP32. The Python file passed syntax compilation during packaging. The ESP32 sketch has not been compiled against your exact board/core/library versions, and the wiring, servo calibration, camera operation and complete hardware behaviour have not been tested here. Test carefully before describing this as a validated release.

The supplied alternative ZIP uses a PCA9685 architecture and different servo definitions, so it is excluded from this direct-GPIO `ESP32Servo` version. The two small LED-blink sketches are also excluded because they are test sketches, not the hand controller.
