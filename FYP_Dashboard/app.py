import os
import logging
import warnings


# ==============================================================================
# 1. SYSTEM SETUP & WARNING SUPPRESSION
# ==============================================================================


# Silence TensorFlow C++ and system warnings (Terminal Visual Studio Code)
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

# Silence TensorFlow and ABSL Python warnings (Terminal Visual Studio Code)
logging.getLogger('tensorflow').setLevel(logging.FATAL)
logging.getLogger('absl').setLevel(logging.FATAL)
warnings.filterwarnings('ignore')

# Silence Flask (Werkzeug) terminal outputs for a cleaner console (Terminal Visual Studio Code)
logging.getLogger('werkzeug').setLevel(logging.ERROR)


# ==============================================================================
# 2. STANDARD IMPORTS & CONFIGURATION
# ==============================================================================


import time
import threading
import webbrowser
import cv2
import numpy as np
import requests
import serial
import keyboard
from flask import Flask, render_template, jsonify, Response
from waitress import serve
from tensorflow.keras.models import load_model


SERIAL_PORT = 'COM9'
BAUD_RATE = 9600
ESP32_STREAM_URL = "http://192.168.4.1:81/stream"
MODEL_PATH = 'fyp_obstacle_model.h5'
WEB_SERVER_PORT = 5000


# ==============================================================================
# 3. GLOBAL STATE VARIABLES
# ==============================================================================


app = Flask(__name__)
lock = threading.Lock()

current_status = "ANALYZING..."
current_confidence = 0.0
output_frame = None
arduino = None

# ==============================================================================
# 4. AI & HARDWARE PROCESSING THREAD
# ==============================================================================


def run_ai_and_hardware():
    global current_status, current_confidence, output_frame, arduino 
    
    print("[SYSTEM] Loading CNN Model...")
    model = load_model(MODEL_PATH)

    # Initialize Arduino Connection (Happens only once)
    print(f"[SYSTEM] Connecting to Arduino UNO on {SERIAL_PORT}...")
    try:
        arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        arduino.write(b"START\n")
        print("[HARDWARE] Serial Communication Established!")
    except Exception as e:
        print(f"[WARNING] Could not connect to Arduino: {e}")
        arduino = None

    frame_counter = 0
    last_sent_command = b'' 
    
    # ---> THE NEW AUTO-RECONNECT LOOP STARTS HERE <---
    while True:
        print(f"[SYSTEM] Intercepting ESP32-CAM stream at {ESP32_STREAM_URL}...")
        try:
            # Attempt to connect to the stream
            stream = requests.get(ESP32_STREAM_URL, stream=True, timeout=5)
            print("[SYSTEM] Video Stream Established!")
            bytes_data = b''
            
            # The streaming loop is now safely inside the try block
            for chunk in stream.iter_content(chunk_size=65536):
                bytes_data += chunk
                
                a = bytes_data.find(b'\xff\xd8') 
                b = bytes_data.find(b'\xff\xd9') 
                
                if a != -1 and b != -1:
                    if b < a:
                        bytes_data = bytes_data[a:]
                        continue
                        
                    jpg_raw = bytes_data[a:b+2]
                    bytes_data = bytes_data[b+2:]
                    
                    frame = cv2.imdecode(np.frombuffer(jpg_raw, dtype=np.uint8), cv2.IMREAD_COLOR)

                    if frame is not None:
                        with lock:
                            output_frame = frame.copy()

                        frame_counter += 1
                        
                        if frame_counter % 4 == 1:
                            try:
                                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                                resized_frame = cv2.resize(frame_rgb, (224, 224))
                                normalized_frame = resized_frame / 255.0
                                reshaped_frame = np.expand_dims(normalized_frame, axis=0)

                                prediction_array = model.predict(reshaped_frame, verbose=0)[0]
                                predicted_index = np.argmax(prediction_array)
                                confidence = prediction_array[predicted_index] * 100
                                
                                current_confidence = round(float(confidence), 1)
                                
                                if predicted_index == 1: 
                                    current_status = "NO OBSTACLE DETECTED"
                                    new_command = b"NO_OBSTACLE\n"
                                else:
                                    current_status = "OBSTACLE DETECTED"
                                    new_command = b"OBSTACLE_DETECTED\n"

                                if new_command != last_sent_command:
                                    if arduino: 
                                        arduino.write(new_command)
                                        print(f"[SERIAL ALERT] Sent state: {current_status}")
                                    last_sent_command = new_command

                            except Exception as e:
                                print(f"[AI ERROR] Failed to process frame: {e}")
                                
        # If the stream drops, this block catches the crash!
        except (requests.exceptions.ConnectionError, requests.exceptions.ReadTimeout) as e:
            print(f"\n[NETWORK WARNING] ESP32-CAM Stream Dropped: {e}")
        except Exception as e:
            print(f"\n[WARNING] Unexpected error: {e}")
            
        # Wait 3 seconds, then the 'while True' loop restarts at the top!
        print("[SYSTEM] Attempting to reconnect to camera in 3 seconds...\n")
        time.sleep(3)


# ==============================================================================
# 5. WEB DASHBOARD VIDEO STREAM
# ==============================================================================


def generate_video():
    """Encodes the latest OpenCV frame as a JPEG for the web browser."""
    global output_frame, lock
    while True:
        with lock:
            if output_frame is None:
                continue
            
            flag, encodedImage = cv2.imencode(".jpg", output_frame)
            if not flag:
                continue
        
        # Yield the image to the webpage in a continuous multipart stream
        yield (b'--frame\r\n' 
               b'Content-Type: image/jpeg\r\n\r\n' + bytearray(encodedImage) + b'\r\n')
        
        time.sleep(0.01) # Small sleep to prevent maxing out the CPU


# ==============================================================================
# 6. FLASK ROUTES
# ==============================================================================


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_video(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/get_ai_data')
def get_ai_data():
    return jsonify({
        "status": current_status,
        "confidence": current_confidence
    })

@app.route('/emergency_stop', methods=['POST'])
def emergency_stop():
    try:
        if arduino:
            arduino.write(b"STOP\n") 
            print("[SYSTEM] Emergency Stop command sent to vehicle!")
            return jsonify({"status": "success", "message": "Car stopped"})
        else:
            return jsonify({"status": "error", "message": "Arduino not connected"})
    except Exception as e:
        print(f"[ERROR] Failed to send stop command: {e}")
        return jsonify({"status": "error", "message": str(e)})

@app.route('/resume_car', methods=['POST'])
def resume_car():
    try:
        if arduino:
            arduino.write(b"START\n") 
            print("[SYSTEM] Resume command sent. Vehicle UNLOCKED!")
            return jsonify({"status": "success", "message": "Car resumed"})
        else:
            return jsonify({"status": "error", "message": "Arduino not connected"})
    except Exception as e:
        print(f"[ERROR] Failed to send resume command: {e}")
        return jsonify({"status": "error", "message": str(e)})


# ==============================================================================
# 7. MAIN EXECUTION
# ==============================================================================


def trigger_terminal_stop():
    """Silently catches the Spacebar/Esc key and stops the car."""
    try:
        if arduino:
            arduino.write(b"STOP\n") 
            print("\n[🚨 EMERGENCY] Keyboard Interrupt: STOP command sent to Arduino!\n")
    except Exception as e:
        pass

def trigger_terminal_resume():
    """Silently catches the Enter key and resumes the car."""
    try:
        if arduino:
            arduino.write(b"START\n") 
            print("\n[▶ RESUME] Keyboard Interrupt: START command sent to Arduino!\n")
    except Exception as e:
        pass


if __name__ == '__main__':
    # 1. Bind the Terminal Hotkeys
    # (These run silently in the background of your computer)
    keyboard.add_hotkey('space', trigger_terminal_stop)
    keyboard.add_hotkey('esc', trigger_terminal_stop)
    keyboard.add_hotkey('enter', trigger_terminal_resume)

    # 2. Start the hardware and AI processing in a background thread
    ai_thread = threading.Thread(target=run_ai_and_hardware, daemon=True)
    ai_thread.start()
    
    url = f"http://localhost:{WEB_SERVER_PORT}"
    print(f"[SERVER] Dashboard is live! Automatically opening {url}...")
    
    threading.Timer(1.5, lambda: webbrowser.open(url)).start()
    
    # 3. Run the production-ready Waitress web server
    serve(app, host='0.0.0.0', port=WEB_SERVER_PORT)


# ==============================================================================






























# import os
# import logging
# import warnings

# # --- 1. SILENCE TENSORFLOW C++ & SYSTEM SPAM ---
# os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
# os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

# # --- 2. SILENCE TENSORFLOW PYTHON SPAM ---
# # This specifically targets that stubborn GPU warning
# logging.getLogger('tensorflow').setLevel(logging.FATAL)
# logging.getLogger('absl').setLevel(logging.FATAL)
# warnings.filterwarnings('ignore')

# from flask import Flask, render_template, jsonify, Response
# import threading
# import time
# import cv2
# import serial
# import numpy as np
# import requests
# import logging
# from waitress import serve
# from tensorflow.keras.models import load_model

# app = Flask(__name__)

# # --- SILENCE THE FLASK TERMINAL SPAM ---
# log = logging.getLogger('werkzeug')
# log.setLevel(logging.ERROR)
# # --------------------------------------

# # --- GLOBAL VARIABLES ---
# current_status = "ANALYZING..."
# current_confidence = 0.0
# output_frame = None
# lock = threading.Lock()

# def run_ai_and_hardware():
#     global current_status, current_confidence, output_frame
    
#     print("[SYSTEM] Loading CNN Model...")
#     model = load_model('fyp_obstacle_model.h5')

#     print("[SYSTEM] Connecting to Arduino UNO...")
#     try:
#         arduino = serial.Serial('COM9', 9600, timeout=1)
#         time.sleep(2)
#         arduino.write(b"START\n")
#         print("[HARDWARE] Serial Communication Connected. Arduino is Connected!")
#     except Exception as e:
#         print(f"Could not connect to Arduino: {e}")
#         arduino = None

#     ESP32_STREAM_URL = "http://192.168.4.1:81/stream"
#     print(f"[SYSTEM] Intercepting ESP32-CAM Raw Data Stream at {ESP32_STREAM_URL}...")
    
#     try:
#         stream = requests.get(ESP32_STREAM_URL, stream=True, timeout=10)
#         print("[SYSTEM] Video Stream Established!")
#     except Exception as e:
#         print(f"Error! Could not connect to stream: {e}")
#         return

#     bytes_data = b''
#     frame_counter = 0
#     last_sent_command = b'' # <--- ADD THIS NEW TRACKER

#     # THE FIX: Restored your original manual byte-parsing loop!
#     for chunk in stream.iter_content(chunk_size=65536):
#         bytes_data += chunk
        
#         # Look for JPEG start and end markers
#         a = bytes_data.find(b'\xff\xd8') 
#         b = bytes_data.find(b'\xff\xd9') 
        
#         if a != -1 and b != -1:
#             if b < a:
#                 bytes_data = bytes_data[a:]
#                 continue
                
#             jpg_raw = bytes_data[a:b+2]
#             bytes_data = bytes_data[b+2:]
            
#             frame = cv2.imdecode(np.frombuffer(jpg_raw, dtype=np.uint8), cv2.IMREAD_COLOR)

#             if frame is not None:
#                 # 1. Safely lock and store the frame for the Web Dashboard to grab
#                 with lock:
#                     output_frame = frame.copy()

#                 frame_counter += 1
                
#                 # 2. Only run the heavy CNN math every 4th frame
#                 if frame_counter % 4 == 1:
#                     try:
#                         frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#                         resized_frame = cv2.resize(frame_rgb, (224, 224))
#                         normalized_frame = resized_frame / 255.0
#                         reshaped_frame = np.expand_dims(normalized_frame, axis=0)

#                         prediction_array = model.predict(reshaped_frame, verbose=0)[0]
#                         predicted_index = np.argmax(prediction_array)
#                         confidence = prediction_array[predicted_index] * 100
                        
#                         current_confidence = round(float(confidence), 1)
#                         print(f"Class: {predicted_index} with {current_confidence:.1f}% confidence")

#                         # 1. Determine what the AI sees
#                         if predicted_index == 1: 
#                             current_status = "NO OBSTACLE DETECTED"
#                             new_command = b"NO_OBSTACLE\n"
#                         else:
#                             current_status = "OBSTACLE DETECTED"
#                             new_command = b"OBSTACLE_DETECTED\n"

#                         # 2. THE ANTI-FLOOD FIX: Only send to Arduino if the command CHANGED!
#                         if new_command != last_sent_command:
#                             if arduino: 
#                                 arduino.write(new_command)
#                                 print(f"[SERIAL ALERT] Sent new state to Arduino: {current_status}")
                            
#                             # Update the tracker so it doesn't send it again next frame
#                             last_sent_command = new_command

#                     except Exception as e:
#                         print(f"[AI ERROR] Failed to process frame: {e}")

# # --- VIDEO GENERATOR FOR THE WEB DASHBOARD ---
# def generate_video():
#     global output_frame, lock
#     while True:
#         with lock:
#             if output_frame is None:
#                 continue
#             # Encode the raw OpenCV frame into a JPEG for the browser
#             (flag, encodedImage) = cv2.imencode(".jpg", output_frame)
#             if not flag:
#                 continue
        
#         # Yield the image back to the webpage in a continuous stream
#         yield(b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + bytearray(encodedImage) + b'\r\n')
#         # Tiny sleep to prevent maxing out the web thread
#         time.sleep(0.01)

# # --- WEB SERVER ROUTES ---
# @app.route('/')
# def home():
#     return render_template('index.html')

# @app.route('/video_feed')
# def video_feed():
#     return Response(generate_video(), mimetype='multipart/x-mixed-replace; boundary=frame')

# @app.route('/get_ai_data')
# def get_ai_data():
#     return jsonify({
#         "status": current_status,
#         "confidence": current_confidence
#     })

# if __name__ == '__main__':
#     ai_thread = threading.Thread(target=run_ai_and_hardware, daemon=True)
#     ai_thread.start()
    
#     print("[SERVER] Screen is live! Open http://localhost:5000 in your web browser.")
    
#     serve(app, host='0.0.0.0', port=5000)
