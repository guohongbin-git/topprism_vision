import torch
import torch.nn as nn
import torchvision.models as models

class MultiScaleResNetClassifier(nn.Module):
    def __init__(self, num_classes=1, backbone='resnet18', pretrained=True):
        super(MultiScaleResNetClassifier, self).__init__()

        if backbone == 'resnet18':
            self.backbone = models.resnet18(pretrained=pretrained)
        elif backbone == 'resnet50':
            self.backbone = models.resnet50(pretrained=pretrained)
        else:
            raise ValueError(f"Unsupported backbone: {backbone}. Choose from ['resnet18', 'resnet50']")

        # Remove the original fully connected layer
        self.backbone = nn.Sequential(*list(self.backbone.children())[:-1])

        # Define adaptive pooling layers for different scales
        self.avgpool = nn.AdaptiveAvgPool2d((1, 1))

        # Define new classification head
        # Calculate input features for the new head
        # ResNet18 output channels for layer1, layer2, layer3, layer4 are 64, 128, 256, 512 respectively
        # After AdaptiveAvgPool2d((1,1)), each becomes a vector of its channel size
        # So, total features = 64 + 128 + 256 + 512 = 960
        # If using ResNet50, it would be 256 + 512 + 1024 + 2048 = 3840
        if backbone == 'resnet18':
            total_in_features = 64 + 128 + 256 + 512
        elif backbone == 'resnet50':
            total_in_features = 256 + 512 + 1024 + 2048

        self.classifier = nn.Sequential(
            nn.Linear(total_in_features, 512),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(512, num_classes)
        )

    def forward(self, x):
        # Extract features from different layers
        x = self.backbone[0](x) # conv1
        x = self.backbone[1](x) # bn1
        x = self.backbone[2](x) # relu
        x = self.backbone[3](x) # maxpool

        feature1 = self.backbone[4](x) # layer1 (64 channels)
        feature2 = self.backbone[5](feature1) # layer2 (128 channels)
        feature3 = self.backbone[6](feature2) # layer3 (256 channels)
        feature4 = self.backbone[7](feature3) # layer4 (512 channels)

        # Apply adaptive pooling and flatten
        f1 = self.avgpool(feature1).view(feature1.size(0), -1)
        f2 = self.avgpool(feature2).view(feature2.size(0), -1)
        f3 = self.avgpool(feature3).view(feature3.size(0), -1)
        f4 = self.avgpool(feature4).view(feature4.size(0), -1)

        # Concatenate features
        fused_features = torch.cat((f1, f2, f3, f4), dim=1)

        # Pass through classifier head
        output = self.classifier(fused_features)
        return output

if __name__ == '__main__':
    # Example Usage:
    # Create a model with ResNet18 backbone
    model_ms_resnet18 = MultiScaleResNetClassifier(backbone='resnet18', pretrained=True)
    print("Multi-Scale ResNet18 based model created:")
    print(model_ms_resnet18)

    # Test with a dummy input
    dummy_input = torch.randn(1, 3, 224, 224) # Batch size 1, 3 channels, 224x224 image
    output = model_ms_resnet18(dummy_input)
    print(f"\nOutput shape for Multi-Scale ResNet18 model: {output.shape}")