"""Experiment 1 - Baseline model (800 vs 100 images, no augmentation).

Run in Google Colab with the dataset in Google Drive:
    FYP_Dataset/
        Class_0/   (no obstacle)
        Class_1/   (obstacle)
"""
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import matplotlib.pyplot as plt

# Mount Google Drive (Colab only)
from google.colab import drive
drive.mount('/content/drive')

# 1. Dataset folder
dataset_path = '/content/drive/MyDrive/FYP_Dataset'

# 2. Preprocess: resize to 128x128 and scale pixels to 0-1 (80% train, 20% validation)
datagen = ImageDataGenerator(rescale=1./255, validation_split=0.2)

train_generator = datagen.flow_from_directory(
    dataset_path, target_size=(128, 128), batch_size=32,
    class_mode='binary', subset='training')

val_generator = datagen.flow_from_directory(
    dataset_path, target_size=(128, 128), batch_size=32,
    class_mode='binary', subset='validation')

# 3. Custom sequential CNN
model = Sequential([
    # Feature extraction
    Conv2D(32, (3, 3), activation='relu', input_shape=(128, 128, 3)),
    MaxPooling2D(2, 2),
    Conv2D(64, (3, 3), activation='relu'),
    MaxPooling2D(2, 2),
    Conv2D(128, (3, 3), activation='relu'),
    MaxPooling2D(2, 2),
    # Classification
    Flatten(),
    Dense(128, activation='relu'),
    Dropout(0.5),                       # prevents memorisation
    Dense(1, activation='sigmoid'),     # 0 = no obstacle, 1 = obstacle
])

model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
model.summary()

# 4. Train
print("Starting training...")
history = model.fit(train_generator, epochs=10, validation_data=val_generator)

# 5. Accuracy graph
plt.plot(history.history['accuracy'])
plt.plot(history.history['val_accuracy'])
plt.title('Model Accuracy (Baseline)')
plt.ylabel('Accuracy')
plt.xlabel('Epoch')
plt.legend(['Train', 'Test'], loc='upper left')
plt.show()
