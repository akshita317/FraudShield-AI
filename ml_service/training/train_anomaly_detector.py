"""
Training script for Autoencoder-based Anomaly Detection
Detects unrealistic product damage patterns
"""

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms
from PIL import Image
import os
from tqdm import tqdm
import json

class AnomalyDataset(Dataset):
    """Dataset for anomaly detection"""
    
    def __init__(self, image_dir, label_file=None, transform=None):
        self.image_dir = image_dir
        self.transform = transform or transforms.Compose([
            transforms.Resize((128, 128)),
            transforms.ToTensor(),
        ])
        
        # Get list of images
        self.image_list = [f for f in os.listdir(image_dir) 
                          if f.lower().endswith(('.jpg', '.png', '.jpeg'))]
        
        # Load anomaly labels if provided
        self.labels = {}
        if label_file and os.path.exists(label_file):
            with open(label_file, 'r') as f:
                self.labels = json.load(f)
    
    def __len__(self):
        return len(self.image_list)
    
    def __getitem__(self, idx):
        img_name = self.image_list[idx]
        img_path = os.path.join(self.image_dir, img_name)
        
        image = Image.open(img_path).convert('RGB')
        if self.transform:
            image = self.transform(image)
        
        return image


class ConvAutoencoder(nn.Module):
    """Convolutional Autoencoder for anomaly detection"""
    
    def __init__(self, input_channels=3):
        super(ConvAutoencoder, self).__init__()
        
        # Encoder
        self.encoder = nn.Sequential(
            nn.Conv2d(input_channels, 32, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.Conv2d(32, 64, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.Conv2d(64, 128, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.Conv2d(128, 256, kernel_size=4, stride=2, padding=1),
            nn.ReLU()
        )
        
        # Decoder
        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(256, 128, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.ConvTranspose2d(128, 64, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.ConvTranspose2d(64, 32, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.ConvTranspose2d(32, input_channels, kernel_size=4, stride=2, padding=1),
            nn.Sigmoid()
        )
    
    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        return decoded


def train_epoch(model, train_loader, optimizer, criterion, device):
    """Train for one epoch"""
    model.train()
    total_loss = 0
    
    progress_bar = tqdm(train_loader, desc='Training')
    
    for images in progress_bar:
        images = images.to(device)
        
        # Forward pass
        reconstructed = model(images)
        loss = criterion(reconstructed, images)
        
        # Backward pass
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
        progress_bar.set_postfix({'loss': total_loss / (len(progress_bar))})
    
    return total_loss / len(train_loader)


def validate(model, val_loader, criterion, device):
    """Validate model"""
    model.eval()
    total_loss = 0
    
    with torch.no_grad():
        for images in tqdm(val_loader, desc='Validating'):
            images = images.to(device)
            
            reconstructed = model(images)
            loss = criterion(reconstructed, images)
            
            total_loss += loss.item()
    
    return total_loss / len(val_loader)


def main():
    """Training pipeline for anomaly detector"""
    
    config = {
        'data_dir': 'data/products',
        'batch_size': 16,
        'num_epochs': 30,
        'learning_rate': 0.001,
        'device': 'cuda' if torch.cuda.is_available() else 'cpu',
        'checkpoint_dir': 'models/'
    }
    
    print(f"Using device: {config['device']}")
    
    # Create datasets
    train_dataset = AnomalyDataset(os.path.join(config['data_dir'], 'train'))
    val_dataset = AnomalyDataset(os.path.join(config['data_dir'], 'val'))
    
    train_loader = DataLoader(train_dataset, batch_size=config['batch_size'], shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=config['batch_size'], shuffle=False)
    
    # Initialize model
    model = ConvAutoencoder().to(config['device'])
    
    # Loss and optimizer
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=config['learning_rate'])
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=10, gamma=0.5)
    
    # Training loop
    best_val_loss = float('inf')
    
    for epoch in range(config['num_epochs']):
        print(f"\nEpoch {epoch+1}/{config['num_epochs']}")
        
        train_loss = train_epoch(model, train_loader, optimizer, criterion, config['device'])
        val_loss = validate(model, val_loader, criterion, config['device'])
        
        print(f"Train Loss: {train_loss:.6f}")
        print(f"Val Loss: {val_loss:.6f}")
        
        # Save best model
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            checkpoint_path = os.path.join(config['checkpoint_dir'], 'autoencoder_anomaly.pth')
            torch.save(model.state_dict(), checkpoint_path)
            print(f"Saved best model with Val Loss: {val_loss:.6f}")
        
        scheduler.step()
    
    print(f"\nTraining complete! Best Val Loss: {best_val_loss:.6f}")


if __name__ == '__main__':
    main()
