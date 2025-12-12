"""
Sample training script for AI Manipulation Detection Model
Uses EfficientNet-B0 fine-tuned on:
- CASIA 2.0 (splicing detection)
- FaceForensics++ (deepfake detection)
- Kaggle AI Generated Images
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms
import numpy as np
from PIL import Image
import os
from tqdm import tqdm
import json

class AIDetectionDataset(Dataset):
    """Dataset for AI manipulation detection"""
    
    def __init__(self, image_dir, label_file, transform=None):
        self.image_dir = image_dir
        self.transform = transform or transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
        
        # Load labels from JSON
        with open(label_file, 'r') as f:
            self.labels = json.load(f)
        
        self.image_list = list(self.labels.keys())
    
    def __len__(self):
        return len(self.image_list)
    
    def __getitem__(self, idx):
        img_name = self.image_list[idx]
        img_path = os.path.join(self.image_dir, img_name)
        
        # Load image
        image = Image.open(img_path).convert('RGB')
        if self.transform:
            image = self.transform(image)
        
        # Get label (1 = AI-generated, 0 = real)
        label = self.labels[img_name]
        
        return image, torch.tensor(label, dtype=torch.float32)


class AIManipulationModel(nn.Module):
    """Fine-tuned EfficientNet-B0 for AI detection"""
    
    def __init__(self, num_classes=1):
        super(AIManipulationModel, self).__init__()
        
        # Load pre-trained EfficientNet-B0
        self.model = models.efficientnet_b0(pretrained=True)
        
        # Modify classifier for binary classification
        in_features = self.model.classifier[1].in_features
        self.model.classifier = nn.Sequential(
            nn.Dropout(0.2),
            nn.Linear(in_features, 128),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(128, num_classes),
            nn.Sigmoid()
        )
    
    def forward(self, x):
        return self.model(x)


def train_epoch(model, train_loader, optimizer, criterion, device):
    """Train for one epoch"""
    model.train()
    total_loss = 0
    correct = 0
    total = 0
    
    progress_bar = tqdm(train_loader, desc='Training')
    
    for images, labels in progress_bar:
        images, labels = images.to(device), labels.to(device).unsqueeze(1)
        
        # Forward pass
        outputs = model(images)
        loss = criterion(outputs, labels)
        
        # Backward pass
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        # Calculate accuracy
        total_loss += loss.item()
        predicted = (outputs > 0.5).float()
        correct += (predicted == labels).sum().item()
        total += labels.size(0)
        
        progress_bar.set_postfix({
            'loss': total_loss / (total / 32),
            'acc': correct / total
        })
    
    return total_loss / len(train_loader), correct / total


def validate(model, val_loader, criterion, device):
    """Validate model"""
    model.eval()
    total_loss = 0
    correct = 0
    total = 0
    
    with torch.no_grad():
        for images, labels in tqdm(val_loader, desc='Validating'):
            images, labels = images.to(device), labels.to(device).unsqueeze(1)
            
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            total_loss += loss.item()
            predicted = (outputs > 0.5).float()
            correct += (predicted == labels).sum().item()
            total += labels.size(0)
    
    return total_loss / len(val_loader), correct / total


def main():
    """Training pipeline"""
    
    # Configuration
    config = {
        'data_dir': 'data/ai_manipulation',
        'train_labels': 'data/ai_manipulation/train_labels.json',
        'val_labels': 'data/ai_manipulation/val_labels.json',
        'batch_size': 32,
        'num_epochs': 20,
        'learning_rate': 0.001,
        'device': 'cuda' if torch.cuda.is_available() else 'cpu',
        'checkpoint_dir': 'models/'
    }
    
    print(f"Using device: {config['device']}")
    
    # Create dataset and dataloader
    train_dataset = AIDetectionDataset(
        os.path.join(config['data_dir'], 'train'),
        config['train_labels']
    )
    
    val_dataset = AIDetectionDataset(
        os.path.join(config['data_dir'], 'val'),
        config['val_labels']
    )
    
    train_loader = DataLoader(train_dataset, batch_size=config['batch_size'], shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=config['batch_size'], shuffle=False)
    
    # Initialize model
    model = AIManipulationModel().to(config['device'])
    
    # Loss function and optimizer
    criterion = nn.BCELoss()
    optimizer = optim.Adam(model.parameters(), lr=config['learning_rate'])
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='max', factor=0.5, patience=3, verbose=True
    )
    
    # Training loop
    best_val_acc = 0
    
    for epoch in range(config['num_epochs']):
        print(f"\nEpoch {epoch+1}/{config['num_epochs']}")
        
        train_loss, train_acc = train_epoch(model, train_loader, optimizer, criterion, config['device'])
        val_loss, val_acc = validate(model, val_loader, criterion, config['device'])
        
        print(f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}")
        print(f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}")
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            checkpoint_path = os.path.join(config['checkpoint_dir'], 'ai_manipulation_model.pth')
            torch.save(model.state_dict(), checkpoint_path)
            print(f"Saved best model with Val Acc: {val_acc:.4f}")
        
        scheduler.step(val_acc)
    
    print(f"\nTraining complete! Best Val Acc: {best_val_acc:.4f}")


if __name__ == '__main__':
    main()
