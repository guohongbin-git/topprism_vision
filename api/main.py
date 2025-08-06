from fastapi import FastAPI, File, UploadFile, HTTPException
from pydantic import BaseModel
import uvicorn
import os
import io
from PIL import Image

# Import our prediction function
# Assuming image_forensics is a sibling directory to api
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from image_forensics.predict import predict_image

app = FastAPI()

# Define the path to the trained model
MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'image_forensics', 'tampered_image_classifier.pth')

# Load the model once when the application starts
# This is a placeholder for actual model loading, as predict_image handles it internally
# For a production setup, you might want to load the model here and pass it to predict_image

class PredictionResult(BaseModel):
    prediction: str
    probability: float

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/predict_recaptured", response_model=PredictionResult)
async def predict_recaptured_image(file: UploadFile = File(...)):
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload an image.")

    try:
        # Read image file content
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes))

        # Save the image temporarily to a file for predict_image function
        # In a real application, you might process directly from bytes if predict_image supports it
        temp_image_path = "temp_uploaded_image.jpg"
        image.save(temp_image_path)

        # Perform prediction
        result, prob = predict_image(temp_image_path, MODEL_PATH)

        # Clean up temporary file
        os.remove(temp_image_path)

        if result is None:
            raise HTTPException(status_code=500, detail="Prediction failed.")

        return PredictionResult(prediction=result, probability=prob)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
