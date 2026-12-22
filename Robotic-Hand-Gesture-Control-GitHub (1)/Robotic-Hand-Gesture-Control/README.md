# Camera-Based Gesture-Controlled Robotic Hand

An ESP32-based five-finger robotic hand featuring real-time camera-based hand gesture recognition and wireless servo control. The system combines computer vision, embedded programming and mechanical actuation to enable gesture-based and manual control of the robotic hand.

## Project Overview

This project focuses on developing a robotic hand capable of replicating human finger movements using camera-based hand tracking. A Python application processes hand gestures through a computer camera and communicates the corresponding servo positions to an ESP32 over Wi-Fi.

The ESP32 also hosts a web-based interface that allows individual finger movements to be controlled manually through a browser.
![Complete Robotic Hand](https://github.com/user-attachments/assets/5762e796-10ce-4243-9b2a-b47fa4f74ed2)

## Key Features

- Five-finger robotic hand with individual servo control.
- Real-time hand gesture tracking using a computer camera.
- Computer vision and landmark detection using OpenCV and MediaPipe.
- ESP32-based wireless communication.
- Web-based manual servo control interface.
- Python-based gesture recognition and control.
- Individual finger movement through servo angle commands.

## Hardware Components

| Component | Description |
|---|---|
| Microcontroller | ESP32 Development Board |
| Actuators | Five MG996R Servo Motors |
| Power Supply | External regulated servo power supply |
| Power Regulation | Buck Converter |
| Battery | LiPo Battery |
| Camera | Computer-connected camera |
| Mechanical Structure | Robotic hand assembly |

*Note: The listed hardware reflects the components reported for the project. Verify the actual wiring and power requirements before operation.*

## ESP32 GPIO Pin Configuration

The supplied firmware uses the following GPIO assignments:

| Finger | ESP32 GPIO |
|---|---|
| Thumb | GPIO 22 |
| Index Finger | GPIO 18 |
| Middle Finger | GPIO 21 |
| Ring Finger | GPIO 23 |
| Little Finger | GPIO 19 |

Verify these connections against your physical circuit before powering the system.

## Software and Technologies

**Embedded Programming**
- C++
- Arduino IDE
- ESP32 Arduino Core
- ESP32Servo Library
- Wi-Fi and WebServer Libraries

**Computer Vision and Gesture Recognition**
- Python
- OpenCV
- MediaPipe
- NumPy

**Communication**
- HTTP GET Requests
- ESP32 Wi-Fi Access Point
- Browser-based Manual Control

## Repository Structure

```text
Camera-Based-Gesture-Controlled-Robotic-Hand/
│
├── README.md
├── .gitignore
│
├── firmware/
│   └── ESP32_Robotic_Hand/
│       └── ESP32_Robotic_Hand.ino
│
└── software/
    └── python_gesture_control/
        ├── gesture_control.py
        └── requirements.txt
```

## Getting Started

### 1. Uploading the ESP32 Firmware

**Requirements:**
- Arduino IDE
- ESP32 board package
- ESP32Servo library

**Steps:**

1. Install Arduino IDE and configure the ESP32 board package.
2. Install the ESP32Servo library.
3. Open `firmware/ESP32_Robotic_Hand/ESP32_Robotic_Hand.ino`.
4. Select the appropriate ESP32 board and COM port.
5. Upload the firmware to the ESP32.
6. Open the Serial Monitor at 115200 baud.

The ESP32 starts a Wi-Fi access point named:

`Prosthetic_Arm`

Connect your computer to this network and open the following address in a browser:

`http://192.168.4.1/`

The webpage provides manual slider-based control of the five fingers.

### 2. Running Camera-Based Gesture Control

**Requirements:**
- Python 3.10 or Python 3.11
- Computer camera
- ESP32 powered and running the uploaded firmware

Navigate to the Python application directory:

```bash
cd software/python_gesture_control
```

**Create a virtual environment:**

```bash
python -m venv .venv
```

**Activate the virtual environment:**

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

**Install dependencies:**

```bash
pip install -r requirements.txt
```

**Run the application:**

```bash
python gesture_control.py
```

The application uses the default computer camera through `cv2.VideoCapture(0)`.

Keep your computer connected to the ESP32 Wi-Fi access point while running the application.

*Note: The MediaPipe hand-landmarker model is downloaded by the application if it is not already available locally. Internet access may be required during the first run.*

## System Architecture and Communication

The project uses a computer-to-microcontroller communication architecture.

1. The computer camera captures real-time hand movements.
2. OpenCV and MediaPipe process the camera feed and detect hand landmarks.
3. The Python application interprets finger positions and calculates corresponding servo angles.
4. HTTP GET requests transmit the calculated positions to the ESP32.
5. The ESP32 processes the received commands and controls the individual servo motors.
6. Alternatively, users can control the fingers manually through the ESP32-hosted webpage.

**Communication Endpoint:**

`http://192.168.4.1/set`

The little-finger command uses the parameter `p` in both the Python application and ESP32 firmware to maintain communication compatibility.

## Safety and Calibration

- Never power MG996R servo motors directly from the ESP32 5V pin.
- Use a separate, adequately rated regulated power supply for the servo motors.
- Connect the external servo supply ground and ESP32 ground together.
- Test each servo individually before connecting the complete mechanism.
- Verify the mechanical travel limits of each finger before operation.
- Do not assume that the full 0–180-degree servo range is mechanically safe.
- Keep fingers clear of moving linkages and pinch points.
- Disconnect power before modifying wiring or mechanical connections.
- Change the development Wi-Fi password before using the system outside a controlled demonstration.

## Verification Status and Limitations

This repository contains an organised version of the supplied ESP32 firmware and Python gesture-control application.

The Python source passed syntax compilation during packaging. The little-finger HTTP parameter was also aligned between the Python application and ESP32 firmware.

However, the following have not been independently verified:

- Compilation against the exact ESP32 board, core and library versions.
- Physical wiring and electrical connections.
- Servo calibration and mechanical movement limits.
- Camera operation and gesture recognition on the target computer.
- Complete end-to-end hardware operation.

The system should therefore be tested carefully on the actual hardware before being considered a fully validated release.

## Development Notes

The supplied alternative ZIP containing PCA9685-based code uses a different hardware architecture and servo configuration. It has intentionally been excluded from this direct-GPIO ESP32Servo implementation.

The LED-blink sketches supplied during development have also been excluded because they are test programs rather than part of the robotic hand controller.

## Project Objective

The objective of this project is to explore the integration of robotics, embedded systems and computer vision to develop an accessible gesture-controlled robotic hand.

The project demonstrates the practical application of microcontroller programming, servo actuation, wireless communication and real-time hand tracking in a single robotic system.
