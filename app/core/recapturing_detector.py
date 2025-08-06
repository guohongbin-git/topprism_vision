import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image
import numpy as np
import logging
import os
import io

# Import our MultiScaleResNetClassifier model
from topprism_vision.image_forensics.model import MultiScaleResNetClassifier

logger = logging.getLogger(__name__)

class RecapturingDetector:
    """
    使用深度学习模型检测图像是否为屏幕翻拍。
    """

    _model = None # Class-level variable to store the loaded model
    _device = None
    _preprocess = None

    def __init__(self):
        """
        初始化检测器并加载模型（如果尚未加载）。
        """
        if RecapturingDetector._model is None:
            RecapturingDetector._device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
            logger.info(f"Loading recapturing detection model on device: {RecapturingDetector._device}")

            # Define the path to the trained model
            # Assuming model is in topprism_vision/image_forensics/tampered_image_classifier.pth
            model_path = os.path.join(
                os.path.dirname(__file__), '..', '..', 'image_forensics', 'tampered_image_classifier.pth'
            )

            RecapturingDetector._model = MultiScaleResNetClassifier(backbone='resnet18', pretrained=False) # pretrained=False as we load our own weights
            try:
                RecapturingDetector._model.load_state_dict(torch.load(model_path, map_location=RecapturingDetector._device))
                RecapturingDetector._model.to(RecapturingDetector._device)
                RecapturingDetector._model.eval() # Set model to evaluation mode
                logger.info("Recapturing detection model loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load recapturing detection model from {model_path}: {e}")
                RecapturingDetector._model = None # Reset to None if loading fails
                raise RuntimeError(f"无法加载翻拍检测模型: {e}")

            # Image transformations (same as training, but without data augmentation)
            RecapturingDetector._preprocess = transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
            ])

        if RecapturingDetector._model is None:
            raise RuntimeError("翻拍检测模型未加载或加载失败。")

    async def analyze(self, image_bytes: bytes) -> dict:
        """
        使用深度学习模型执行翻拍检测分析。
        :param image_bytes: 输入图像的字节流。
        """
        if RecapturingDetector._model is None or RecapturingDetector._preprocess is None:
            raise RuntimeError("翻拍检测模型或预处理管道未初始化。")

        try:
            image = Image.open(io.BytesIO(image_bytes)).convert('RGB')

            # Preprocess the image
            input_tensor = RecapturingDetector._preprocess(image).unsqueeze(0) # Add batch dimension
            input_tensor = input_tensor.to(RecapturingDetector._device)

            # Make prediction
            with torch.no_grad():
                outputs = RecapturingDetector._model(input_tensor)
                prediction_prob = torch.sigmoid(outputs).item() # Get probability

            # Interpret prediction
            recaptured = prediction_prob >= 0.5
            confidence = float(round(prediction_prob, 3))

            reason = "检测到图像为翻拍。" if recaptured else "检测到图像为非翻拍。"

            return {
                "recaptured": bool(recaptured),
                "confidence": confidence,
                "reason": reason,
                "details": {
                    "prediction_probability": confidence,
                }
            }

        except Exception as e:
            logger.error(f"深度学习模型分析时发生错误: {e}", exc_info=True)
            return {
                "recaptured": False,
                "confidence": 0.0,
                "reason": f"处理时发生异常: {e}",
                "details": None
            }
