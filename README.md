[Uploading github_repository_readme.md…]()
<div align="center">
  <h1>🚗 Vision-Based CNN Self-Driving Car Prototype</h1>

  <p>
    <b>An autonomous vehicle prototype combining a Custom Convolutional Neural Network (CNN) for obstacle detection, a real-time web telemetry dashboard, and sensor-driven hardware control.</b>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/TensorFlow-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white" alt="TensorFlow" />
    <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
    <img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
    <img src="https://img.shields.io/badge/Arduino-00979D?style=for-the-badge&logo=arduino&logoColor=white" alt="Arduino" />
  </p>
</div>

---

## 📖 About The Project

**Vision-Based CNN Self-Driving Car Prototype** is a Final Year Project (FYP) designed to demonstrate real-time autonomous navigation using computer vision and embedded sensor fusion.

The system integrates a **Custom Convolutional Neural Network (CNN)** trained on a balanced simulation dataset with a live **ESP32-CAM** video stream, a **Flask** telemetry dashboard, and an **Arduino UNO** microcontroller. Together, they enable real-time obstacle recognition, adaptive speed control, emergency collision braking, and infrared lane keeping.

---

## ✨ Key Features

### 🧠 Computer Vision & AI
- **Real-Time Obstacle Classification:** Processes live ESP32-CAM video frames to classify track conditions and detect obstacles on the road.
- **Confidence Telemetry:** Displays live prediction status and confidence percentages directly on the web dashboard.

### 🚘 Autonomous Vehicle Control
- **Emergency Collision Override:** Ultrasonic distance sensing (`<= 20 cm`) immediately halts the motors to prevent physical collisions.
- **Adaptive Velocity Scaling:** Automatically adjusts vehicle speed between cruising mode and cautious crawl mode when an obstacle is detected ahead.
- **Infrared Lane Tracking:** Dual IR sensors handle differential steering to keep the vehicle centered within lane boundaries.

### 🖥️ Web Dashboard & Safety Controls
- **Live Video Feed:** Streams real-time camera footage from the vehicle to the browser.
- **Instant Manual Overrides:** Includes one-click **Emergency Stop** and **Resume** controls on the dashboard alongside keyboard hotkeys (`Space` / `Esc` / `Enter`).

---

## 🔬 Machine Learning Model

### Custom CNN (Deep Learning)
Built from scratch in **Google Colab** to ensure lightweight, low-latency inference on edge hardware:
- **Dataset Balancing:** Trained on a balanced **900-image simulation dataset** (100 images across 9 track/obstacle classes) curated using **Random Undersampling** to prevent majority-class bias.
- **Preprocessing:** Images resized to `224x224`, converted to `RGB`, and normalized to `[0.0, 1.0]`.
- **Architecture:** Sequential network featuring `Conv2D`, `MaxPooling2D`, `Flatten`, `Dense`, and `Dropout(0.5)` layers with a 9-class `Softmax` output.
- **Performance:** Achieved **83.33% validation accuracy** and **83.63% F1-score**.

*The exported model weights (`fyp_obstacle_model.h5`) are stored in the `FYP_Dashboard/` directory.*

---

## 🧰 Tech Stack

| Category | Technologies |
| :--- | :--- |
| **Deep Learning & Vision** | Python, TensorFlow, Keras, OpenCV, NumPy, Google Colab |
| **Web Dashboard** | Flask, Waitress, HTML, CSS, JavaScript |
| **Hardware & Embedded** | Arduino UNO (C++), ESP32-CAM, HC-SR04 Ultrasonic Sensor, TCRT5000 IR Sensors |
| **Communication** | HTTP MJPEG Stream, Bluetooth / Serial (`PySerial`) |

---

## 🖼️ Gallery

#### Dashboard & Prototype Views
- **Live Telemetry Dashboard:** <br> <img src="screenshots/dashboard.png" width="700" />
- **Hardware Prototype Setup:** <br> <img src="screenshots/prototype.png" width="700" />

#### Model Evaluation
- **Confusion Matrix & Training Curves:** <br> <img src="screenshots/evaluation.png" width="700" />

---

## 📁 Project Structure

```text
Vision-Based-CNN-Self-Driving-Car-Prototype/
├── FYP_Dashboard/
│   ├── templates/
│   │   └── index.html
│   ├── app.py
│   └── fyp_obstacle_model.h5
├── screenshots/
│   ├── dashboard.png
│   ├── prototype.png
│   └── evaluation.png
└── README.md
```
