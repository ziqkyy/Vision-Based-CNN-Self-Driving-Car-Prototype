"""Experiment 2 - Balanced dataset (800 vs 800 images, after augmentation)."""
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import matplotlib.pyplot as plt

# 1. The balanced dataset
dataset_path = '/content/drive/MyDrive/FYP_Dataset/ALL_IMAGES'

# 2. Rescale only - the augmentation was already done and saved (80:20 split)
datagen = ImageDataGenerator(rescale=1./255, validation_split=0.2)

train_generator = datagen.flow_from_directory(
    dataset_path, target_size=(128, 128), batch_size=32,
    class_mode='binary', subset='training')

val_generator = datagen.flow_from_directory(
    dataset_path, target_size=(128, 128), batch_size=32,
    class_mode='binary', subset='validation')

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
print("Starting Experiment 2 Training...")
history = model.fit(train_generator, epochs=15, validation_data=val_generator)

# 5. Accuracy graph
plt.plot(history.history['accuracy'], label='Train Accuracy')
plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
plt.title('Experiment 2: Balanced Dataset Accuracy')
plt.ylabel('Accuracy')
plt.xlabel('Epoch')
plt.legend()
plt.show()

# 6. Save the model
model.save('/content/drive/MyDrive/autonomous_car_brain.h5')
print("Model saved successfully as .h5 file in your Google Drive!")
