from fastapi import APIRouter, UploadFile, File, HTTPException, Request, status # Added Request, status
from typing import List
from PIL import Image
import io # Added for Image.open(io.BytesIO(contents))
import logging # 导入logging
import os # 导入os
import sys # 导入sys

# 导入 ShopMatcher
from topprism_vision.app.shop_matcher import ShopMatcher

router = APIRouter()

from topprism_vision.app.core.exif_reader import ExifReader
from topprism_vision.app.core.shopsign_detector import ShopSignDetector
from topprism_vision.app.core.recapturing_detector import RecapturingDetector

logger = logging.getLogger(__name__)

# No longer instantiate detectors globally here, they are in app.main.py lifespan

@router.post("/exif", summary="提取图片EXIF信息")
async def detect_exif(file: UploadFile = File(...)):
    """
    接收上传的图片文件，并返回其EXIF数据。
    """
    try:
        # 异步读取文件内容
        contents = await file.read()
        # 使用文件内容初始化ExifReader
        reader = ExifReader(contents)
        # 获取所有EXIF数据
        exif_data = reader.get_all_data()
        
        if not exif_data or not any(v != "未知" for k, v in exif_data.items() if k != "GPS信息"):
             return {"filename": file.filename, "message": "未在此图片中找到有效的EXIF信息。"}

        return {"filename": file.filename, "exif_data": exif_data}

    except Exception as e:
        # 捕获潜在的解析错误或其他异常
        raise HTTPException(status_code=500, detail=f"处理文件时发生错误: {str(e)}")

@router.post("/shopsign", summary="检测门店招牌")
async def detect_shopsign(request: Request, file: UploadFile = File(...)): # Added request
    """
    分析图片中的店招，并提取相关文本信息。
    """
    try:
        contents = await file.read()
        logger.info(f"Received file {file.filename} for shopsign detection. Size: {len(contents)} bytes.")
        # Access instance from app.state
        result = await request.app.state.shopsign_detector_instance.analyze(image_bytes=contents)
        logger.info(f"Shop sign detection for {file.filename} completed. Result: {result}")
        return {"filename": file.filename, "analysis_result": result}
    except ValueError as e:
        logger.error(f"ValueError in shopsign detection for {file.filename}: {e}", exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        logger.error(f"RuntimeError (model loading/init) in shopsign detection for {file.filename}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"模型加载或初始化失败: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error in shopsign detection for {file.filename}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"处理文件时发生错误: {str(e)}")

@router.post("/recapturing", summary="翻拍检测")
async def detect_recapturing(request: Request, file: UploadFile = File(...)): # Added request
    """
    通过多特征融合分析，检测图像是否为屏幕翻拍。
    """
    try:
        contents = await file.read()
        # Access instance from app.state
        result = await request.app.state.recapturing_detector_instance.analyze(image_bytes=contents)
        return {"filename": file.filename, "analysis_result": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理文件时发生错误: {str(e)}")

@router.post("/tamper", summary="通用篡改检测")
async def detect_tamper(file: UploadFile = File(...)):
    """
    利用LLM分析图片，识别潜在的篡改迹象。
    """
    # 占位实现
    return {"filename": file.filename, "message": "Tamper detection not implemented yet."}

@router.post("/comprehensive", summary="综合分析")
async def comprehensive_analysis(file: UploadFile = File(...)):
    """
    结合所有检测结果，生成综合分析报告。
    """
    # 占位实现
    return {"filename": file.filename, "message": "Comprehensive analysis not implemented yet."}

@router.post("/shop-match", summary="门店匹配")
async def shop_match(file: UploadFile = File(...)):
    """
    利用GPS和POI信息进行店铺匹配。
    """
    logger.info(f"接收到文件: {file.filename}, 类型: {file.content_type}")
    
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="上传文件不是图片格式")

    try:
        image_bytes = await file.read()
        original_filename = file.filename if file.filename else "uploaded_image"

        

        matcher = ShopMatcher()
        result = await matcher.match_shop(image_bytes, original_filename)

        if "error" in result:
            logger.error(f"门店匹配失败: {result["error"]}")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["error"])
        
        logger.info("门店匹配成功")
        return JSONResponse(content=result, status_code=status.HTTP_200_OK)

    except HTTPException as e:
        raise e # 重新抛出HTTPException，FastAPI会处理
    except Exception as e:
        logger.exception("处理门店匹配请求时发生未预期错误")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"内部服务器错误: {str(e)}")


