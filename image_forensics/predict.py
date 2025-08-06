import torch
from torchvision import transforms
from PIL import Image
import os

from model import MultiScaleResNetClassifier

def predict_image(image_path, model_path, backbone='resnet18'):
    # 1. Device configuration
    device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    print(f"Using device: {device}")

    # 2. Load the model
    model = MultiScaleResNetClassifier(backbone=backbone, pretrained=False) # pretrained=False as we load our own weights
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.to(device)
    model.eval() # Set model to evaluation mode

    # 3. Image transformations (same as training, but without data augmentation)
    preprocess = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    # 4. Load and preprocess the image
    if not os.path.exists(image_path):
        print(f"Error: Image file not found at {image_path}")
        return None

    try:
        image = Image.open(image_path).convert('RGB')
        image = preprocess(image).unsqueeze(0) # Add batch dimension
    except Exception as e:
        print(f"Error loading or preprocessing image {image_path}: {e}")
        return None

    # 5. Make prediction
    with torch.no_grad():
        image = image.to(device)
        outputs = model(image)
        prediction = torch.sigmoid(outputs).item() # Get probability

    # 6. Interpret prediction
    if prediction >= 0.5:
        return "翻拍 (Recaptured)", prediction
    else:
        return "非翻拍 (Original)", prediction

if __name__ == '__main__':
    # Example Usage:
    # Replace with the actual path to your saved model and an image you want to test
    model_path = '/Users/guohongbin/projects/kangkong1.0/topprism_vision/image_forensics/tampered_image_classifier.pth'

    # Example image paths (replace with your actual image paths)
    # You can use an image from your '翻拍' or '非翻拍' folders for testing
    tampered_example_image = '/Users/guohongbin/projects/kangkong1.0/topprism_vision/翻拍/B001B0JY71_0.jpg' # Replace with an actual tampered image path
    original_example_image = '/Users/guohongbin/projects/kangkong1.0/topprism_vision/非翻拍/B001B16YWY_0.jpg' # Replace with an actual original image path

    print(f"\nTesting tampered image: {tampered_example_image}")
    result, prob = predict_image(tampered_example_image, model_path)
    if result:
        print(f"Prediction: {result}, Probability: {prob:.4f}")

    print(f"\nTesting original image: {original_example_image}")
    result, prob = predict_image(original_example_image, model_path)
    if result:
        print(f"Prediction: {result}, Probability: {prob:.4f}")

    # Test with a non-existent image
    print("\nTesting non-existent image:")
    predict_image("non_existent_image.jpg", model_path)
