import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, random_split
from torchvision import transforms

from dataset import TamperedImageDataset
from model import MultiScaleResNetClassifier

def train_model(tampered_dir, original_dir, num_epochs=10, batch_size=32, learning_rate=0.001, backbone='resnet18', validation_split=0.2, save_path=None):
    # 1. Device configuration
    device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    print(f"Using device: {device}")

    # 2. Data transformations
    data_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    # 3. Dataset and DataLoader
    full_dataset = TamperedImageDataset(tampered_dir, original_dir, transform=data_transform)

    if len(full_dataset) == 0:
        print("Error: No images found in the dataset. Training cannot proceed.")
        return

    # Split dataset into training and validation sets
    val_size = int(len(full_dataset) * validation_split)
    train_size = len(full_dataset) - val_size
    train_dataset, val_dataset = random_split(full_dataset, [train_size, val_size])

    train_dataloader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_dataloader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False) # No need to shuffle validation data

    print(f"Dataset split: {len(train_dataset)} training samples, {len(val_dataset)} validation samples.")

    # 4. Model initialization
    model = MultiScaleResNetClassifier(backbone=backbone, pretrained=True).to(device)

    # 5. Loss and optimizer
    criterion = nn.BCEWithLogitsLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    # 6. Training loop
    print("\nStarting training...")
    for epoch in range(num_epochs):
        model.train()
        running_loss = 0.0
        for i, (images, labels) in enumerate(train_dataloader):
            images = images.to(device)
            labels = labels.to(device).view(-1, 1)

            # Forward pass
            outputs = model(images)
            loss = criterion(outputs, labels)

            # Backward and optimize
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            running_loss += loss.item()

        avg_train_loss = running_loss / len(train_dataloader)
        print(f'Epoch [{epoch+1}/{num_epochs}] - Training Loss: {avg_train_loss:.4f}')

        # 7. Validation phase
        model.eval()
        val_running_loss = 0.0
        correct = 0
        total = 0
        with torch.no_grad():
            for images, labels in val_dataloader:
                images = images.to(device)
                labels = labels.to(device).view(-1, 1)

                outputs = model(images)
                loss = criterion(outputs, labels)
                val_running_loss += loss.item()

                predicted = (torch.sigmoid(outputs) > 0.5).float()
                total += labels.size(0)
                correct += (predicted == labels).sum().item()

        avg_val_loss = val_running_loss / len(val_dataloader)
        val_accuracy = 100 * correct / total
        print(f'Epoch [{epoch+1}/{num_epochs}] - Validation Loss: {avg_val_loss:.4f}, Validation Accuracy: {val_accuracy:.2f}%')

    print("Training complete.")

    # Save the trained model
    if save_path:
        torch.save(model.state_dict(), save_path)
        print(f"Model saved to {save_path}")

if __name__ == '__main__':
    tampered_images_path = '/Users/guohongbin/projects/kangkong1.0/topprism_vision/翻拍'
    original_images_path = '/Users/guohongbin/projects/kangkong1.0/topprism_vision/非翻拍'
    model_save_path = '/Users/guohongbin/projects/kangkong1.0/topprism_vision/image_forensics/tampered_image_classifier.pth'

    # Run training
    train_model(tampered_images_path, original_images_path, num_epochs=20, batch_size=16, learning_rate=0.00005, backbone='resnet18', validation_split=0.2, save_path=model_save_path)
