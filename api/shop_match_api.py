import logging
import os
import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse

# 导入 ShopMatcher
from topprism_vision.app.shop_matcher import ShopMatcher

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="门店匹配API", description="提供门店图片与高德POI匹配服务")

@app.post("/shop-match/")
async def shop_match_endpoint(
    file: UploadFile = File(..., description="要进行门店匹配的图片文件")
):
    """
    接收图片文件，进行门店匹配分析，并返回匹配结果。
    
    - **file**: 上传的图片文件 (支持 JPG, JPEG, PNG)
    
    返回:
    - 成功时返回门店匹配的详细结果。
    - 失败时返回错误信息。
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

if __name__ == "__main__":
    # 为了让uvicorn能够找到模块，需要将项目根目录添加到PYTHONPATH
    # 或者直接在项目根目录运行此文件
    # 例如: uvicorn topprism_vision.api.shop_match_api:app --host 0.0.0.0 --port 8000 --reload
    # 或者在当前文件目录下运行: python shop_match_api.py (需要手动设置PYTHONPATH)
    
    # 确保项目根目录在sys.path中，以便正确导入 topprism_vision 包
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
