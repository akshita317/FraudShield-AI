# Training Scripts and Data Preparation

This directory contains scripts for training the ML models for FraudShield AI.

## Scripts

### 1. `train_ai_manipulation.py`
Trains the AI manipulation detection model using EfficientNet-B0.

**Datasets used:**
- CASIA 2.0 (splicing detection)
- FaceForensics++ (deepfake detection)
- Kaggle AI Generated Images

**Usage:**
```bash
python train_ai_manipulation.py
```

**Expected directory structure:**
```
data/ai_manipulation/
├── train/
│   ├── image1.jpg (label: 0 = real, 1 = AI-generated)
│   └── ...
├── val/
│   └── ...
├── train_labels.json
└── val_labels.json
```

---

### 2. `train_anomaly_detector.py`
Trains the Convolutional Autoencoder for product anomaly detection.

**Dataset:**
- Real product images (eggs, fruits, packages, etc.)

**Usage:**
```bash
python train_anomaly_detector.py
```

**Expected directory structure:**
```
data/products/
├── train/
│   └── image1.jpg
├── val/
│   └── image1.jpg
```

---

### 3. `data_preparation.py`
Utilities for dataset creation, augmentation, and preprocessing.

**Functions:**
- `create_ai_manipulation_dataset()` - Organize raw images into train/val splits
- `create_anomaly_detection_dataset()` - Prepare product images
- `apply_augmentation()` - Data augmentation for training
- `download_datasets()` - Reference guide for downloading public datasets

**Usage:**
```python
from data_preparation import create_ai_manipulation_dataset

create_ai_manipulation_dataset(
    source_dir='raw_data/',
    output_dir='data/ai_manipulation/',
    split_ratio=0.8
)
```

---

## Public Datasets

### For AI Detection Training:
1. **CASIA 2.0**
   - URL: https://www.kaggle.com/datasets/sophatvathana/casia-dataset
   - Size: ~21k images
   - Splicing and copy-move forgery

2. **FaceForensics++**
   - URL: https://github.com/ondyari/FaceForensics
   - Size: ~1000 deepfake videos
   - High-quality video forgery dataset

3. **Kaggle AI Generated Images**
   - URL: https://www.kaggle.com/datasets/
   - Search: "ai generated images"
   - Various AI generation methods

### For Anomaly Detection Training:
- **COCO Dataset**: https://cocodataset.org/
- **Open Images Dataset**: https://storage.googleapis.com/openimages/web/index.html
- **ImageNet Subsets**: https://www.image-net.org/

---

## Training Configuration

### AI Manipulation Model
```yaml
Model: EfficientNet-B0
Input Size: 224x224
Batch Size: 32
Epochs: 20
Learning Rate: 0.001
Optimizer: Adam
Loss: Binary Cross-Entropy
```

### Anomaly Detection Model
```yaml
Model: Convolutional Autoencoder
Input Size: 128x128
Batch Size: 16
Epochs: 30
Learning Rate: 0.001
Optimizer: Adam
Loss: MSE
```

---

## GPU Requirements

**Recommended:**
- NVIDIA GPU with 6GB+ VRAM (RTX 3060 or better)
- CUDA 11.x
- cuDNN 8.x

**Installation:**
```bash
# For NVIDIA GPUs
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

---

## Training Output

After successful training:
- `models/ai_manipulation_model.pth` - Trained AI detection model
- `models/autoencoder_anomaly.pth` - Trained anomaly detection model

These models are loaded by the ML service for inference.

---

## Data Augmentation

The training pipeline includes:
- Horizontal flipping
- Random rotation (±30°)
- Gaussian noise
- Color jittering
- Brightness/contrast adjustment
- Perspective transformation

This helps improve model robustness and prevents overfitting.

---

## Next Steps

1. Download datasets from links above
2. Organize into expected directory structure
3. Run data preparation scripts
4. Execute training scripts
5. Monitor training with tensorboard (optional)
6. Move trained models to `ml_service/models/`

---

## Troubleshooting

**Out of Memory (OOM)**
- Reduce batch size (e.g., 16 → 8)
- Use gradient accumulation
- Use mixed precision training

**Low Validation Accuracy**
- Increase training epochs
- Adjust learning rate
- Check data augmentation settings
- Ensure proper train/val split

**Models not loading in inference**
- Check model path in `ml_modules/`
- Verify PyTorch/TensorFlow versions match
- Run `python models/check_model.py` to validate

---

## References

- EfficientNet: https://arxiv.org/abs/1905.11946
- Autoencoder for Anomaly Detection: https://arxiv.org/abs/2004.11976
- PRNU Noise Analysis: https://arxiv.org/abs/1806.02812
