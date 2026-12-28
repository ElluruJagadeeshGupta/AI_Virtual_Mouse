# 🚀 AI Virtual Mouse Using Hand Gestures and Voice Control

An AI-powered virtual mouse application that allows users to control their computer using **real-time hand gestures and voice commands** without depending entirely on a physical mouse.

Built using Python, OpenCV, MediaPipe, and computer vision technologies, this project provides an interactive way to interact with a computer through hand movements and voice instructions.

---

## 📌 Project Overview

The AI Virtual Mouse uses a webcam to detect and track hand movements in real time. It identifies specific gestures and translates them into computer mouse operations such as cursor movement, left-click, right-click, and scrolling.

In addition to gesture recognition, the application integrates voice commands to provide hands-free control of selected computer operations.

A Tkinter-based dashboard provides an interface to monitor the application, manage controls, and view gesture statistics.

## ✨ Key Features

- 🖐️ **Real-Time Hand Tracking:** Detects and tracks 21 hand landmarks using MediaPipe.
- 🖱️ **Virtual Cursor Movement:** Controls the mouse cursor using index finger movement.
- 👆 **Left Click:** Uses a thumb and index finger pinch gesture.
- ✊ **Right Click:** Uses a closed-fist gesture.
- ↕️ **Scrolling:** Supports scrolling through a two-finger gesture.
- 🎙️ **Voice Control:** Executes computer operations using voice commands.
- 📊 **Interactive Dashboard:** Displays webcam feed, gesture status, and application controls.
- ⚡ **FPS Monitoring:** Displays real-time application performance.
- 📈 **Gesture Statistics:** Tracks gesture activity and recent gesture history.
- 📸 **Screenshot Capture:** Captures screenshots using a voice command.
- 🛑 **Emergency Stop:** Supports an emergency stop using the ESC key.
- 🎚️ **Customizable Controls:** Includes sensitivity settings and gesture enable/disable options.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| OpenCV | Webcam access and image processing |
| MediaPipe | Hand landmark detection |
| PyAutoGUI | Mouse automation |
| Tkinter | Graphical user interface |
| SpeechRecognition | Voice command recognition |
| SoundDevice | Microphone audio input |
| NumPy | Numerical and audio processing |
| Pillow | Image processing and display |

## 🏗️ Project Architecture

The application follows this general workflow:

1. Webcam captures real-time video.
2. OpenCV processes the video frames.
3. MediaPipe detects and tracks hand landmarks.
4. Gesture recognition identifies hand movements.
5. PyAutoGUI translates recognized gestures into mouse actions.
6. Voice recognition processes spoken commands.
7. The Tkinter dashboard displays application status and statistics.

## 🎮 Supported Voice Commands

| Voice Command | Action |
|---|---|
| Start mouse | Starts virtual mouse control |
| Stop mouse | Stops virtual mouse control |
| Open browser | Opens the web browser |
| Take screenshot | Captures a screenshot |
| Exit application | Closes the application |

**Note:** Voice recognition uses Google's speech recognition service and requires an internet connection.

## 💻 Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd AI-Virtual-Mouse-Using-Hand-Gestures-and-Voice-Control
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Run the Application

```bash
python dashboard.py
```

## 📷 Project Screenshots

Add your actual application screenshots to the `screenshots` folder and display them here.

### Main Dashboard

![Main Dashboard](screenshots/main-dashboard.png)

### Hand Tracking

![Hand Tracking](screenshots/hand-tracking.png)

### Gesture Control

![Gesture Control](screenshots/gesture-control.png)

### Voice Control

![Voice Control](screenshots/voice-control.png)

### Gesture Statistics

![Statistics](screenshots/statistics.png)

## ⚙️ System Requirements

- Windows computer
- Python environment
- Webcam
- Microphone
- Internet connection for online voice recognition
- Required Python dependencies

## 🔮 Future Improvements

- Improved gesture recognition accuracy.
- Customizable hand gestures.
- Voice feedback using text-to-speech.
- Better scrolling and cursor smoothness.
- Performance optimization.
- Additional hands-free computer operations.

## 🎯 Learning Outcomes

Through this project, I gained practical experience in:

- Computer Vision and real-time image processing.
- Hand landmark detection and gesture recognition.
- Python automation and desktop application development.
- Voice recognition integration.
- Multithreading and GUI development.
- Integrating multiple Python libraries into one application.

## 👨‍💻 Developer

**Jagadeesh Gupta**

Computer Science and Engineering Student

GitHub: [ElluruJagadeeshGupta]https://github.com/ElluruJagadeeshGupta
---

⭐ If you find this project interesting, consider giving this repository a star!

**Built with Python, Computer Vision