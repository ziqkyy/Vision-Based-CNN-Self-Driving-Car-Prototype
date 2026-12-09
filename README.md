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
    <img src="https://img.shields.io/badge/ESP32--CAM-E7352C?style=for-the-badge&logo=espressif&logoColor=white" alt="ESP32-CAM" />
  </p>

  <img src="vision-cnn-self-driving-prototype/docs/images/prototype-front.jpg" width="600" alt="Car prototype" />
</div>

---

## 📖 About The Project

**Vision-Based CNN Self-Driving Car Prototype** is a Final Year Project (FYP, CSP650) at **Universiti Teknologi MARA (UiTM)**, designed to demonstrate real-time autonomous navigation using computer vision and embedded sensor fusion.

The system integrates a **Custom Convolutional Neural Network (CNN)** trained on a balanced dataset with a live **ESP32-CAM** video stream, a **Flask** telemetry dashboard, and an **Arduino UNO** microcontroller. Together, they enable real-time obstacle recognition, adaptive speed control, emergency collision braking, and infrared lane keeping.

---

## ⚙️ How It Works

<img src="vision-cnn-self-driving-prototype/docs/images/system-architecture.png" width="800" alt="System architecture" />

1. **ESP32-CAM (on the car)** creates its own Wi-Fi access point and streams live MJPEG video (`http://192.168.4.1:81/stream`).
2. **Python dashboard (on a laptop)** reads the stream, runs every 4th frame through the CNN and decides `OBSTACLE_DETECTED` or `NO_OBSTACLE`. It sends the decision to the car over Bluetooth serial and shows the live video, the result and its confidence in a web page.
3. **Arduino UNO (on the car)** drives the motors: it keeps the car in its lane with the IR sensors, slows down when the CNN sees an obstacle, and brakes when the ultrasonic sensor reads 20 cm or less.

---

## ✨ Key Features

### 🧠 Computer Vision & AI
- **Real-Time Obstacle Classification:** Processes live ESP32-CAM video frames to classify track conditions and detect obstacles on the road.
- **Confidence Telemetry:** Displays live prediction status and confidence percentages directly on the web dashboard.
- **Auto-Reconnect:** If the camera stream drops, the dashboard reconnects automatically every 3 seconds.

### 🚘 Autonomous Vehicle Control
- **Emergency Collision Override:** When an obstacle is detected and the ultrasonic distance is `<= 20 cm`, the motors stop immediately to prevent a collision.
- **Adaptive Velocity Scaling (Predictive Distance Planning):** Automatically switches between cruising speed and a cautious crawl when an obstacle is detected ahead.
- **Infrared Lane Tracking:** Dual TCRT5000 IR sensors handle differential steering to keep the vehicle centred within the lane boundaries.
- **Handshake Safety Lock:** The car stays locked until the dashboard sends `START`, so it never moves before the AI is connected.

### 🖥️ Web Dashboard & Safety Controls
- **Live Video Feed:** Streams real-time camera footage from the vehicle to the browser.
- **Instant Manual Overrides:** One-click **Emergency Stop** and **Resume** on the dashboard, plus keyboard hotkeys (`Space` / `Esc` to stop, `Enter` to resume).

---

## 🔬 Machine Learning Model

### Custom CNN (Deep Learning)
Built from scratch in **Google Colab** for lightweight, low-latency inference:
- **Dataset Balancing:** Fine-tuned on a balanced **900-image dataset** (100 images in each of 9 classes: Clear Road, Car, Bicycle, Truck, Person, Fence, Plant, Garbage Bin, Obstacle), reduced from 8,678 images with **Random Undersampling** to prevent majority-class bias.
- **Preprocessing:** Images resized to `224x224`, converted to `RGB`, and normalised to `[0.0, 1.0]`.
- **Architecture:** Sequential network of `Conv2D`, `MaxPooling2D`, `Flatten`, `Dense`, and `Dropout(0.5)` layers with a 9-class `Softmax` output.
- **Performance (90:10 split):** **83.33% accuracy**, 85.71% precision and **83.63% F1-score**.

| Phase | Images | Split | Accuracy | Precision | Recall | F1-Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Preliminary | 8,678 | 70:30 | 78.34% | 77.61% | 78.34% | 77.55% |
| Preliminary | 8,678 | 80:20 | 78.48% | 80.52% | 78.48% | 77.89% |
| Preliminary | 8,678 | 90:10 | 82.16% | 84.31% | 82.16% | 82.39% |
| Fine-Tuning | 900 | 70:30 | 71.48% | 76.94% | 71.48% | 70.41% |
| Fine-Tuning | 900 | 80:20 | 79.44% | 81.64% | 79.44% | 79.66% |
| **Fine-Tuning** | **900** | **90:10** | **83.33%** | **85.71%** | **83.33%** | **83.63%** |

> **Model weights:** `fyp_obstacle_model.h5` (~128 MB) is over GitHub's 100 MB file limit, so it is **not** in the repository. Download it from the **[Releases](../../releases)** page and place it in `dashboard/`.

### Early Experiments (`training/`)
The `training/` folder holds the Google Colab code from the first stage of the project, a binary *Obstacle / No Obstacle* classifier (`128x128`, sigmoid output):

| Script | Experiment |
| :--- | :--- |
| `01_baseline_experiment.py` | Baseline: 800 vs 100 images, no augmentation |
| `02_data_augmentation.py` | Grows the smaller class to 800 images (rotation, shift, zoom, brightness, flip) |
| `03_balanced_experiment.py` | Balanced dataset: 800 vs 800 |
| `04_data_split_experiments.py` | 70:30, 80:20 and 90:10 splits: accuracy, loss, latency / FPS, confusion matrix |

---

## 🧰 Tech Stack

| Category | Technologies |
| :--- | :--- |
| **Deep Learning & Vision** | Python, TensorFlow, Keras, OpenCV, NumPy, scikit-learn, Google Colab |
| **Web Dashboard** | Flask, Waitress, HTML, CSS, JavaScript |
| **Hardware & Embedded** | Arduino UNO (C++), ESP32-CAM (AI Thinker), HC-SR04 Ultrasonic Sensor, TCRT5000 IR Sensors |
| **Chassis** | KUONGSHUN AD176 ESP32 WiFi Camera Mecanum 4WD Smart Robot Car V2.0 |
| **Communication** | HTTP MJPEG Stream, Bluetooth / Serial (`PySerial`) |

---

## 🚀 Getting Started

### 1. Upload the Arduino code (Arduino IDE)
- `arduino/ARDUINO_UNO/ARDUINO_UNO.ino` → the **Arduino UNO**.
- `arduino/ESP32-CAM_VISUAL_TRANSMISSION_LOGIC/` → the **ESP32-CAM** (board: *AI Thinker ESP32-CAM*).
  > ⚠️ Set your own Wi-Fi name and password at the top of the `.ino` first (8 characters or more).
- Windows may need the **CH340** USB driver for the board.

### 2. Run the dashboard
```bash
cd dashboard
pip install -r ../requirements.txt
python app.py
```
- Connect the laptop to the car's Wi-Fi.
- Pair the car's Bluetooth module and set `SERIAL_PORT` in `app.py` to its COM port (default `COM9`).
- Put `fyp_obstacle_model.h5` in `dashboard/` (from the Releases page).
- The dashboard opens at **http://localhost:5000**.

---

## 🖼️ Gallery

#### Dashboard & Prototype Views
- **Live Telemetry Dashboard - No Obstacle:** <br> <img src="vision-cnn-self-driving-prototype/docs/images/ui/no-obstacle.png" width="700" />
- **Live Telemetry Dashboard - Obstacle Detected:** <br> <img src="vision-cnn-self-driving-prototype/docs/images/ui/obstacle.png" width="700" />
- **Hardware Prototype Setup:** <br> <img src="vision-cnn-self-driving-prototype/docs/images/prototype-top.jpg" width="700" />
- **Test Track:** <br> <img src="vision-cnn-self-driving-prototype/docs/images/simulation-track.png" width="700" />

#### Model Evaluation (Preliminary Phase, 90:10 Split)
- **Confusion Matrix:** <br> <img src="vision-cnn-self-driving-prototype/docs/images/results/90_10-confusion-matrix.png" width="700" />
- **Classification Report:** <br> <img src="vision-cnn-self-driving-prototype/docs/images/results/90_10-classification-report.png" width="500" />

More graphs are in [`docs/images/results`](vision-cnn-self-driving-prototype/docs/images/results).

---

## 📁 Project Structure

```text
vision-cnn-self-driving-prototype/
├── arduino/
│   ├── ARDUINO_UNO/
│   │   └── ARDUINO_UNO.ino                        # Motors, IR lane keeping, ultrasonic braking, Bluetooth commands
│   └── ESP32-CAM_VISUAL_TRANSMISSION_LOGIC/
│       ├── ESP32-CAM_VISUAL_TRANSMISSION_LOGIC.ino  # Wi-Fi access point + camera stream
│       ├── ESP32-CAM_HARDWARE_INITIALIZATION.cpp    # Camera configuration
│       └── App_Manual_Car.cpp                       # Manual remote control
├── dashboard/
│   ├── templates/
│   │   └── index.html
│   ├── static/
│   │   └── uitm_logo.png
│   ├── app.py                                     # CNN inference, serial link, Flask dashboard
│   └── fyp_obstacle_model.h5                      # (download from Releases)
├── training/                                      # Google Colab experiments
├── docs/
│   └── images/                                    # Architecture, prototype, results, UI screenshots
├── requirements.txt
└── README.md
```

---

## 👤 Author

**Muhamad Haziq Iqmal bin Mohd Izani**<br>
Universiti Teknologi MARA (UiTM)
