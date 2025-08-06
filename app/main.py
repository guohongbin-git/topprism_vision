import os
import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

os.environ["TRANSFORMERS_NO_TF"] = "1" # Ensure TensorFlow is not imported by HuggingFace Transformers

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from topprism_vision.app.api.endpoints import detection

# Import detectors for global instantiation
from topprism_vision.app.core.shopsign_detector import ShopSignDetector
from topprism_vision.app.core.recapturing_detector import RecapturingDetector

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the ML model
    app.state.shopsign_detector_instance = ShopSignDetector()
    # RecapturingDetector also loads models, so instantiate it here
    app.state.recapturing_detector_instance = RecapturingDetector()
    yield
    # Clean up the ML models and release the resources
    # (No specific cleanup needed for these models, but good practice)

app = FastAPI(
    title="Topprism Vision API",
    description="一个用于图像分析和检测的系统，提供包括EXIF、店招、篡改和摩尔纹在内的多项检测功能。",
    version="1.0.0",
    lifespan=lifespan # Register the lifespan context manager
)

# --- 添加CORS中间件 ---
# 定义允许的源列表
origins = [
    "http://localhost",
    "http://localhost:3000", # React前端的开发服务器地址
    "http://127.0.0.1",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"], # 允许所有HTTP方法
    allow_headers=["*"], # 允许所有HTTP头
)
# --------------------

# 包含检测相关的路由
app.include_router(detection.router, prefix="/api/detect", tags=["Detection"])

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to Topprism Vision API"}