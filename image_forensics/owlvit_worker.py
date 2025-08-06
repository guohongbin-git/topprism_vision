import os
os.environ["TRANSFORMERS_NO_TF"] = "1" # Ensure TensorFlow is not imported by HuggingFace Transformers

import torch
from PIL import Image
import numpy as np
import io
import json
import sys
import logging

from transformers import AutoProcessor, AutoModelForZeroShotObjectDetection

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Global variables for model and processor
_processor = None
_model = None
_device = None

def _load_owlvit_model():
    global _processor, _model, _device
    if _model is None:
        _device = "cpu"
        logger.info(f"OWL-ViT worker using device: {_device}")
        try:
            _processor = AutoProcessor.from_pretrained("/Users/guohongbin/.cache/huggingface/hub/models--google--owlvit-base-patch16")
            _model = AutoModelForZeroShotObjectDetection.from_pretrained("/Users/guohongbin/.cache/huggingface/hub/models--google--owlvit-base-patch16").to(_device)
            _model.eval() # Set to evaluation mode
            logger.info("OWL-ViT model and processor loaded successfully in worker.")
        except Exception as e:
            logger.error(f"Failed to load OWL-ViT model or processor in worker: {e}")
            sys.exit(1) # Exit if model loading fails

def detect_objects_with_owlvit(image_bytes: bytes, candidate_labels: list[str]) -> list[dict]:
    _load_owlvit_model()

    try:
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        
        texts = candidate_labels
        inputs = _processor(text=texts, images=image, return_tensors="pt").to(_device)

        with torch.no_grad():
            outputs = _model(**inputs)

        target_sizes = torch.tensor([image.size[::-1]])
        results = _processor.post_process_object_detection(outputs=outputs, target_sizes=target_sizes, threshold=0.1)
        
        formatted_results = []
        for score, label, box in zip(results[0]["scores"], results[0]["labels"], results[0]["boxes"]):
            box = [round(i, 2) for i in box.tolist()]
            if score > 0.1: # You might need to tune this threshold
                formatted_results.append({
                    "box": {'xmin': box[0], 'ymin': box[1], 'xmax': box[2], 'ymax': box[3]},
                    "label": label,
                    "score": score.item()
                })
        return formatted_results

    except Exception as e:
        logger.error(f"Error during OWL-ViT detection in worker: {e}", exc_info=True)
        return [] # Return empty list on error

if __name__ == "__main__":
    # This script expects the image path and candidate labels as JSON string arguments
    try:
        image_path = sys.argv[1]
        candidate_labels_json = sys.argv[2]
        candidate_labels = json.loads(candidate_labels_json)

        with open(image_path, "rb") as f:
            image_bytes = f.read()

        results = detect_objects_with_owlvit(image_bytes, candidate_labels)
        print(json.dumps(results, ensure_ascii=False))
    except Exception as e:
        logger.error(f"OWL-ViT worker main execution error: {e}", exc_info=True)
        print(json.dumps({"error": str(e)}), ensure_ascii=False) # Print error to stdout
        sys.exit(1)
