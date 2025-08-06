import torch
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image
import os
import glob

class TamperedImageDataset(Dataset):
    def __init__(self, tampered_dir, original_dir, transform=None):
        self.tampered_dir = tampered_dir
        self.original_dir = original_dir
        self.transform = transform

        self.image_paths = []
        self.labels = []

        # Load tampered images (label 1)
        for ext in ['*.jpg', '*.jpeg', '*.png', '*.bmp']:
            self.image_paths.extend(glob.glob(os.path.join(tampered_dir, ext)))
            self.labels.extend([1] * len(glob.glob(os.path.join(tampered_dir, ext))))

        # Load original images (label 0)
        for ext in ['*.jpg', '*.jpeg', '*.png', '*.bmp']:
            self.image_paths.extend(glob.glob(os.path.join(original_dir, ext)))
            self.labels.extend([0] * len(glob.glob(os.path.join(original_dir, ext))))

        print(f"Found {len(self.image_paths)} images: {self.labels.count(1)} tampered, {self.labels.count(0)} original.")
        if len(self.image_paths) == 0:
            print("Warning: No images found in the specified directories. Please check paths and file types.")

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        img_path = self.image_paths[idx]
        label = self.labels[idx]

        try:
            image = Image.open(img_path).convert('RGB') # Convert to RGB to handle grayscale and other formats consistently
        except Exception as e:
            print(f"Error loading image {img_path}: {e}")
            # Return a dummy tensor if image loading fails, or handle more robustly
            return torch.zeros((3, 224, 224)), -1 # Dummy tensor, and an invalid label

        if self.transform:
            image = self.transform(image)

        return image, torch.tensor(label, dtype=torch.float32)

if __name__ == '__main__':
    # Example Usage:
    tampered_path = '/Users/guohongbin/projects/kangkong1.0/topprism_vision/翻拍'
    original_path = '/Users/guohongbin/projects/kangkong1.0/topprism_vision/非翻拍'

    # Define transformations
    data_transform = transforms.Compose([
        transforms.Resize((224, 224)), # Resize images to 224x224 for ResNet
        transforms.RandomHorizontalFlip(), # Randomly flip the image horizontally
        transforms.RandomRotation(10),     # Randomly rotate the image by up to 10 degrees
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1), # Randomly change brightness, contrast, saturation, and hue
        transforms.ToTensor(),         # Convert PIL Image to PyTorch Tensor
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]) # ImageNet normalization
    ])

    dataset = TamperedImageDataset(tampered_path, original_path, transform=data_transform)
    dataloader = DataLoader(dataset, batch_size=4, shuffle=True)

    print(f"Dataset size: {len(dataset)}")

    # Test iterating through a batch
    if len(dataset) > 0:
        for images, labels in dataloader:
            print(f"Batch image shape: {images.shape}")
            print(f"Batch labels: {labels}")
            break
    else:
        print("No data to load for example usage.")
