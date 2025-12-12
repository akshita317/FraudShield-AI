"""
Data preparation and augmentation utilities for training
"""

import cv2
import numpy as np
from PIL import Image
import os
import json
from tqdm import tqdm
import albumentations as A


def create_ai_manipulation_dataset(source_dir, output_dir, split_ratio=0.8):
    """
    Create AI manipulation dataset with train/val splits
    Expected structure:
    source_dir/
        real/
            image1.jpg
            image2.jpg
        ai_generated/
            image1.jpg
            image2.jpg
    """
    
    os.makedirs(f"{output_dir}/train", exist_ok=True)
    os.makedirs(f"{output_dir}/val", exist_ok=True)
    
    train_labels = {}
    val_labels = {}
    
    # Process real images (label = 0)
    real_dir = f"{source_dir}/real"
    if os.path.exists(real_dir):
        images = [f for f in os.listdir(real_dir) if f.lower().endswith(('.jpg', '.png'))]
        split_point = int(len(images) * split_ratio)
        
        for i, img_file in enumerate(tqdm(images, desc="Processing real images")):
            src_path = f"{real_dir}/{img_file}"
            
            if i < split_point:
                dst_path = f"{output_dir}/train/{img_file}"
                train_labels[img_file] = 0
            else:
                dst_path = f"{output_dir}/val/{img_file}"
                val_labels[img_file] = 0
            
            # Copy image
            img = cv2.imread(src_path)
            cv2.imwrite(dst_path, img)
    
    # Process AI-generated images (label = 1)
    ai_dir = f"{source_dir}/ai_generated"
    if os.path.exists(ai_dir):
        images = [f for f in os.listdir(ai_dir) if f.lower().endswith(('.jpg', '.png'))]
        split_point = int(len(images) * split_ratio)
        
        for i, img_file in enumerate(tqdm(images, desc="Processing AI images")):
            src_path = f"{ai_dir}/{img_file}"
            
            if i < split_point:
                dst_path = f"{output_dir}/train/{img_file}"
                train_labels[img_file] = 1
            else:
                dst_path = f"{output_dir}/val/{img_file}"
                val_labels[img_file] = 1
            
            # Copy image
            img = cv2.imread(src_path)
            cv2.imwrite(dst_path, img)
    
    # Save labels
    with open(f"{output_dir}/train_labels.json", 'w') as f:
        json.dump(train_labels, f)
    
    with open(f"{output_dir}/val_labels.json", 'w') as f:
        json.dump(val_labels, f)
    
    print(f"Dataset created: {len(train_labels)} train, {len(val_labels)} val")


def apply_augmentation(image_path, output_dir, num_augmentations=5):
    """
    Apply data augmentation to image
    """
    
    img = cv2.imread(image_path)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Define augmentation pipeline
    transform = A.Compose([
        A.HorizontalFlip(p=0.5),
        A.Rotate(limit=30, p=0.7),
        A.GaussNoise(p=0.5),
        A.GaussianBlur(blur_limit=3, p=0.5),
        A.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, p=0.5),
        A.RandomBrightnessContrast(p=0.5),
        A.Perspective(scale=(0.05, 0.1), p=0.5)
    ], bbox_params=A.BboxParams(format='pascal_voc', min_visibility=0.3))
    
    # Generate augmentations
    base_name = os.path.basename(image_path).split('.')[0]
    
    for i in range(num_augmentations):
        augmented = transform(image=img)
        aug_img = augmented['image']
        
        # Convert back to BGR for OpenCV
        aug_img = cv2.cvtColor(aug_img, cv2.COLOR_RGB2BGR)
        
        output_path = f"{output_dir}/{base_name}_aug_{i}.jpg"
        cv2.imwrite(output_path, aug_img)


def create_anomaly_detection_dataset(source_dir, output_dir, split_ratio=0.8):
    """
    Create product image dataset for anomaly detection
    Expected structure:
    source_dir/
        eggs/
        fruits/
        packages/
    """
    
    os.makedirs(f"{output_dir}/train", exist_ok=True)
    os.makedirs(f"{output_dir}/val", exist_ok=True)
    
    # Get all images
    all_images = []
    for category in os.listdir(source_dir):
        category_path = f"{source_dir}/{category}"
        if os.path.isdir(category_path):
            for img_file in os.listdir(category_path):
                if img_file.lower().endswith(('.jpg', '.png')):
                    all_images.append((category_path, img_file))
    
    # Shuffle and split
    np.random.shuffle(all_images)
    split_point = int(len(all_images) * split_ratio)
    
    # Copy images
    for i, (src_dir, img_file) in enumerate(tqdm(all_images, desc="Creating anomaly dataset")):
        src_path = f"{src_dir}/{img_file}"
        
        if i < split_point:
            dst_path = f"{output_dir}/train/{img_file}"
        else:
            dst_path = f"{output_dir}/val/{img_file}"
        
        img = cv2.imread(src_path)
        cv2.imwrite(dst_path, img)
    
    print(f"Anomaly dataset created: {split_point} train, {len(all_images) - split_point} val")


def download_datasets():
    """
    Download public datasets for training
    This is a reference script - requires manual execution
    """
    
    print("""
    Datasets to download:
    
    1. CASIA 2.0 (Splicing detection):
       - https://www.kaggle.com/datasets/sophatvathana/casia-dataset
       - Place in: data/casia/
    
    2. FaceForensics++ (Deepfake detection):
       - https://github.com/ondyari/FaceForensics
       - Place in: data/faceforensics/
    
    3. Kaggle AI Generated Images:
       - https://www.kaggle.com/datasets/
       - Search for AI generated images
       - Place in: data/ai_generated/
    
    4. Product Images (for anomaly detection):
       - Create synthetic dataset or use:
       - https://www.kaggle.com/datasets/datasets with product images
       - Place in: data/products/
    
    After downloading, run:
    - create_ai_manipulation_dataset()
    - create_anomaly_detection_dataset()
    """)


if __name__ == '__main__':
    # Example usage
    print("Data preparation utilities loaded")
    print("Run create_ai_manipulation_dataset() or create_anomaly_detection_dataset()")
