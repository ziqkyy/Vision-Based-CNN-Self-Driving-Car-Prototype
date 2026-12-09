"""Data augmentation - grows the smaller class to 800 images so both classes are balanced."""
import os
import glob
import gc
from tensorflow.keras.preprocessing.image import ImageDataGenerator, load_img, img_to_array, save_img

# 1. Folders in Google Drive
input_folder = '/content/drive/MyDrive/FYP_Dataset/ALL_IMAGES/Class_0_RAW'
output_folder = '/content/drive/MyDrive/FYP_Dataset/ALL_IMAGES/Class_0_Balanced'
os.makedirs(output_folder, exist_ok=True)

# 2. Augmentation rules
datagen = ImageDataGenerator(
    rotation_range=15,
    width_shift_range=0.1,
    zoom_range=0.2,
    brightness_range=[0.3, 0.8],
    horizontal_flip=True,
    fill_mode='nearest',
)

# 3. Load the images
image_paths = glob.glob(os.path.join(input_folder, '*.jpg'))

if len(image_paths) == 0:
    print("Error: No images found.")
else:
    target_total = 800
    current_count = 0
    print(f"Generating synthetic data to reach {target_total} images...")

    while current_count < target_total:
        for img_path in image_paths:
            if current_count >= target_total:
                break

            img = load_img(img_path)
            x = img_to_array(img)
            x = x.reshape((1,) + x.shape)

            # Generate and save one augmented version
            for batch in datagen.flow(x, batch_size=1):
                new_img = batch[0]
                save_path = os.path.join(output_folder, f"aug_safe_{current_count}.jpg")
                save_img(save_path, new_img)
                current_count += 1
                break

            # Free memory so Colab does not run out of RAM
            del img, x, new_img, batch
            gc.collect()

    print(f"Success! Your balanced dataset of {target_total} Class 0 images is ready.")
