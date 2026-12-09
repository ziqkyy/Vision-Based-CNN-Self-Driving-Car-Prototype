"""Experiment 3 - Data splitting (70:30, 80:20, 90:10).

Change TEST_SPLIT and run once per split. Measures inference latency / FPS, prints the
classification report and draws the accuracy, loss and confusion-matrix graphs.
"""
import time
import gc

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.preprocessing.image import ImageDataGenerator

# ==========================================
# 1. CHANGE THIS NUMBER FOR EACH EXPERIMENT
#    0.3 = 70:30   0.2 = 80:20   0.1 = 90:10
# ==========================================
TEST_SPLIT = 0.3

dataset_path = '/content/drive/MyDrive/FYP_Dataset/ALL_IMAGES'
train_pct = 100 - int(TEST_SPLIT * 100)
test_pct = int(TEST_SPLIT * 100)

print(f"\n--- STARTING EXPERIMENT: {train_pct}:{test_pct} SPLIT ---")

# Clear the RAM before starting
tf.keras.backend.clear_session()
gc.collect()

# 2. Data generators
datagen = ImageDataGenerator(rescale=1./255, validation_split=TEST_SPLIT)

train_generator = datagen.flow_from_directory(
    dataset_path, target_size=(128, 128), batch_size=32,
    class_mode='binary', subset='training')

# shuffle=False so the predictions line up with the true labels
val_generator = datagen.flow_from_directory(
    dataset_path, target_size=(128, 128), batch_size=32,
    class_mode='binary', subset='validation', shuffle=False)

# 3. CNN
model = Sequential([
    Conv2D(32, (3, 3), activation='relu', input_shape=(128, 128, 3)),
    MaxPooling2D(2, 2),
    Conv2D(64, (3, 3), activation='relu'),
    MaxPooling2D(2, 2),
    Conv2D(128, (3, 3), activation='relu'),
    MaxPooling2D(2, 2),
    Flatten(),
    Dense(128, activation='relu'),
    Dropout(0.5),
    Dense(1, activation='sigmoid'),
])

model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

# 4. Train
history = model.fit(train_generator, epochs=10, validation_data=val_generator, verbose=1)

# 5. Latency test
print("\n--- MEASURING INFERENCE LATENCY ---")
start_time = time.time()
predictions = model.predict(val_generator)
total_time = time.time() - start_time
total_images = val_generator.samples

latency_ms = (total_time / total_images) * 1000
fps = 1000 / latency_ms
print(f"Total time to process {total_images} images: {total_time:.2f} seconds")
print(f"Average Latency per frame: {latency_ms:.2f} ms")
print(f"Estimated Real-Time Speed: {fps:.0f} Frames Per Second (FPS)")

# 6. Precision and recall
print("\n--- CLASSIFICATION REPORT (PRECISION & RECALL) ---")
true_labels = val_generator.classes
predicted_labels = (predictions > 0.5).astype(int).reshape(-1)
print(classification_report(true_labels, predicted_labels,
                            target_names=['Class 0 (Safe)', 'Class 1 (Obstacle)']))
print(f"--- EXPERIMENT {train_pct}:{test_pct} COMPLETE ---")

# 7. Graphs
print(f"\n--- GENERATING GRAPHS FOR {train_pct}:{test_pct} SPLIT ---")

plt.figure(figsize=(8, 4))
plt.plot(history.history['accuracy'], label='Training Accuracy', linewidth=2, color='blue')
plt.plot(history.history['val_accuracy'], label='Validation Accuracy', linewidth=2, color='cyan')
plt.title(f'Model Accuracy ({train_pct}:{test_pct} Split)', fontsize=14)
plt.ylabel('Accuracy', fontsize=12)
plt.xlabel('Epoch', fontsize=12)
plt.legend(loc='lower right')
plt.grid(True, linestyle='--', alpha=0.7)
plt.show()

plt.figure(figsize=(8, 4))
plt.plot(history.history['loss'], label='Training Loss', linewidth=2, color='red')
plt.plot(history.history['val_loss'], label='Validation Loss', linewidth=2, color='orange')
plt.title(f'Model Loss / Cross-Entropy ({train_pct}:{test_pct} Split)', fontsize=14)
plt.ylabel('Loss (Error Rate)', fontsize=12)
plt.xlabel('Epoch', fontsize=12)
plt.legend(loc='upper right')
plt.grid(True, linestyle='--', alpha=0.7)
plt.show()

cm = confusion_matrix(true_labels, predicted_labels)
plt.figure(figsize=(6, 5))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', annot_kws={"size": 14},
            xticklabels=['Class 0 (Safe)', 'Class 1 (Obstacle)'],
            yticklabels=['Class 0 (Safe)', 'Class 1 (Obstacle)'])
plt.title(f'Confusion Matrix ({train_pct}:{test_pct} Split)', fontsize=14)
plt.ylabel('True Reality (Actual Object)', fontsize=12)
plt.xlabel("AI Prediction (Car's Guess)", fontsize=12)
plt.show()

# 8. Save this experiment's model
save_path = f'/content/drive/MyDrive/FYP_Dataset/Split_Data_{train_pct}_{test_pct}.h5'
model.save(save_path)
print(f"\n---> SUCCESS: Model saved permanently at {save_path}")
