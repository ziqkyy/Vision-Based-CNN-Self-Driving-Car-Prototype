# Vision-Based CNN Self-Driving Prototype

Final Year Project (CSP650), Universiti Teknologi MARA (UiTM).

A small 4WD robot car that uses a camera and a Convolutional Neural Network (CNN) to tell whether the road ahead
is clear or blocked, combined with Arduino-based lane keeping and an ultrasonic safety brake.

![Prototype](docs/images/prototype-front.jpg)

## How it works

![System architecture](docs/images/system-architecture.png)

1. **ESP32-CAM** (on the car) creates its own Wi-Fi access point and streams live video
   (`http://192.168.4.1:81/stream`).
2. **Python dashboard** (on a laptop) reads the stream, runs every 4th frame through the CNN and decides
   `OBSTACLE_DETECTED` or `NO_OBSTACLE`. It sends the decision to the car over Bluetooth serial and shows the
   live video, the result and its confidence in a web page (Flask + Waitress, port 5000).
3. **Arduino UNO** (on the car) drives the motors:
   - follows the black lane with three line-tracking sensors;
   - **Predictive Distance Planning**: when the CNN reports an obstacle it slows down and creeps forward,
     and brakes fully once the ultrasonic sensor reads 20 cm or less;
   - **Handshake safety lock**: the car will not move until the laptop sends `START`; the dashboard's
     Emergency Stop sends `STOP`.

## Repository layout

```
arduino/
  ARDUINO_UNO/                           Motor control, lane keeping, ultrasonic braking, Bluetooth commands
  ESP32-CAM_VISUAL_TRANSMISSION_LOGIC/   Wi-Fi access point + camera stream (and manual app control)
dashboard/
  app.py                                 CNN inference, serial link to the car, Flask web dashboard
  templates/index.html                   Dashboard page
training/                                Google Colab training code for the CNN experiments
docs/images/                             Architecture, prototype photos, results, UI screenshots
```

## Hardware

- KUONGSHUN AD176 ESP32 WiFi Camera Mecanum 4WD Smart Robot Car V2.0 (Arduino UNO + ESP32-CAM)
- HC-SR04 ultrasonic sensor, 3 line-tracking sensors, Bluetooth serial module
- A laptop running the dashboard

## Running it

### 1. Upload the Arduino code (Arduino IDE)

- `arduino/ARDUINO_UNO/ARDUINO_UNO.ino` -> the Arduino UNO.
- `arduino/ESP32-CAM_VISUAL_TRANSMISSION_LOGIC/` -> the ESP32-CAM (board: AI Thinker ESP32-CAM).
  **Set your own Wi-Fi name and password** at the top of the `.ino` first (8 characters or more).
- Windows may need the CH340 USB driver for the board.

### 2. Start the dashboard

```bash
cd dashboard
pip install -r ../requirements.txt
python app.py
```

- Connect the laptop to the car's Wi-Fi.
- Pair the car's Bluetooth module and set `SERIAL_PORT` in `app.py` to its COM port (default `COM9`).
- Put the trained model at `dashboard/fyp_obstacle_model.h5` (see below).
- The dashboard opens at `http://localhost:5000`.

## The model

The trained model is **not** in this repository: it is about 128 MB, over GitHub's 100 MB file limit.
Download `fyp_obstacle_model.h5` from this repository's **Releases** page and put it in `dashboard/`,
or train your own with the scripts in `training/`.

The deployed model is a sequential CNN (3 x Conv2D + MaxPooling, Dense 128, Dropout 0.5) with a 224 x 224 x 3
input and a softmax output (Class 0 = obstacle, Class 1 = no obstacle, as read by `app.py`).

## Training experiments (`training/`)

Run in Google Colab with the dataset in Google Drive (`FYP_Dataset/ALL_IMAGES/<class folders>`).

| Script | Experiment |
|---|---|
| `01_baseline_experiment.py` | Baseline: 800 vs 100 images, no augmentation |
| `02_data_augmentation.py` | Grows the smaller class to 800 images (rotation, shift, zoom, brightness, flip) |
| `03_balanced_experiment.py` | Balanced dataset: 800 vs 800 |
| `04_data_split_experiments.py` | 70:30, 80:20 and 90:10 splits: accuracy, loss, latency / FPS, confusion matrix |

The experiment scripts use 128 x 128 images and a single sigmoid output.

### Results (balanced dataset)

| Split | Accuracy | Latency per frame | Speed |
|---|---|---|---|
| 70:30 | 0.99 | 88.39 ms | ~11 FPS |
| 80:20 | 0.99 | 96.15 ms | ~10 FPS |
| 90:10 | 0.99 | 131.44 ms | ~8 FPS |

![Confusion matrix 80:20](docs/images/results/80_20-confusion-matrix.png)

More graphs are in [`docs/images/results`](docs/images/results).

## Dashboard

| No obstacle | Obstacle detected |
|---|---|
| ![](docs/images/ui/no-obstacle.png) | ![](docs/images/ui/obstacle.png) |

## Author

Muhamad Haziq Iqmal bin Mohd Izani - Universiti Teknologi MARA (UiTM)
