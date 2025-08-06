import torch
from PIL import Image
import numpy as np
import io
import os
import logging
import tempfile
import sys
from pydantic import BaseModel, Field
import subprocess
import json
import re

# For EasyOCR
import easyocr

# For LLM interaction
from topprism_vision.config.settings import LLM_CONFIG
from topprism_vision.app.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)

# Pydantic models for structured LLM output
class ShopSignAnalysisResult(BaseModel):
    is_clear_readable: bool = Field(..., description="招牌是否清晰可读")
    main_info: str = Field(..., description="招牌上主要包含的信息")
    style_type: str = Field(..., description="招牌的风格和类型")
    is_abnormal: bool = Field(..., description="招牌是否存在异常（例如：破损、遮挡、与实际经营不符等）")
    overall_status: str = Field(..., description="综合判断该招牌是否符合门店的正常经营状态")
    reasoning: str = Field(..., description="LLM做出判断的详细依据")

class FirstPassResult(BaseModel):
    has_signboard: bool = Field(..., description="图片中是否存在门店招牌")
    sign_text_elements: list[str] = Field(..., description="招牌上识别出的文字列表")

class ShopSignDetector:
    """
    A detector for shop signs using a two-stage strategy:
    1. A first pass with an LLM to identify candidate text on the sign.
    2. Precise object detection using OWL-ViT v2 with the text as dynamic queries.
    """

    _easyocr_reader = None
    _llm_client = None
    _device = None

    def __init__(self):
        if ShopSignDetector._device is None:
            ShopSignDetector._device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
            logger.info(f"ShopSignDetector using device: {ShopSignDetector._device}")

        if ShopSignDetector._easyocr_reader is None:
            logger.info("Loading EasyOCR reader...")
            try:
                # ShopSignDetector._easyocr_reader = easyocr.Reader(['ch_sim', 'en'], gpu=(ShopSignDetector._device == "cuda")) # Commented out
                logger.info("EasyOCR reader loading skipped as per user request.") # Added log
            except Exception as e:
                logger.error(f"Failed to load EasyOCR reader: {e}", exc_info=True)
                raise RuntimeError(f"无法加载EasyOCR reader: {e}")

        if ShopSignDetector._llm_client is None:
            logger.info("Initializing LLM client...")
            try:
                ShopSignDetector._llm_client = LLMClient(
                    base_url=LLM_CONFIG["base_url"],
                    model_name=LLM_CONFIG["model_name"],
                    timeout=180
                )
                logger.info("LLM client initialized successfully.")
            except Exception as e:
                logger.error(f"Failed to initialize LLM client: {e}", exc_info=True)
                raise RuntimeError(f"无法初始化LLM客户端: {e}")

    async def analyze(self, image_bytes: bytes) -> dict:
        """
        Analyzes an image to detect and assess a shop sign.

        Args:
            image_bytes: The byte stream of the input image.

        Returns:
            A dictionary with the detection results.
        """
        logger.info("Starting shop sign analysis process.")
        try:
            image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
            logger.info(f"Image loaded successfully, size: {image.size}")

            # Stage 1: LLM First-Pass Analysis
            logger.info("Starting Stage 1: LLM first-pass analysis.")
            first_pass_prompt = """你是一个专业的图像分析专家。请仔细检查这张图片，并生成一份详细的商业店面分析报告。报告中需要包含以下信息：
1. 图片中是否存在门店招牌。
2. 如果存在招牌，请列出招牌上所有清晰可辨的文字内容。
请以自然语言撰写报告，无需遵循特定格式，但请确保包含上述关键信息。
"""
            try:
                # The `analyze_images` method expects file paths, not bytes.
                # Let's save the bytes to a temporary file.
                with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_image:
                    temp_image.write(image_bytes)
                    temp_image_path = temp_image.name

                raw_response_text = await self._llm_client.analyze_images(
                    [temp_image_path],
                    first_pass_prompt
                )
                
                # Clean up the temporary file
                os.unlink(temp_image_path)

                logger.info(f"LLM raw response for first pass: {raw_response_text}") # Added log

                if not raw_response_text:
                    raise ValueError("LLM returned an empty response.")

                has_signboard = False
                sign_text_elements = []

                # Determine has_signboard based on presence of relevant sections or keywords
                if any(keyword in raw_response_text for keyword in ["店铺名称:", "招牌设计:", "店面标识:", "招牌", "门店招牌"]):
                    has_signboard = True

                # Extract signboard text elements from various parts of the report
                extracted_texts = []

                # 1. Extract from "店铺名称:"
                shop_name_match = re.search(r"店铺名称:\s*([^\n\r(]+)(?:\s*\([^)]+\))?", raw_response_text)
                if shop_name_match:
                    extracted_texts.append(shop_name_match.group(1).strip())

                # 2. Extract from "招牌设计:"
                sign_design_match = re.search(r"招牌设计:\s*([^\n\r]+)", raw_response_text)
                if sign_design_match:
                    design_text = sign_design_match.group(1)
                    # Extract text within quotes
                    quoted_texts = re.findall(r"“([^”]+)”", design_text)
                    extracted_texts.extend(quoted_texts)
                    # Extract general words (Chinese characters, English letters, numbers)
                    general_words = re.findall(r"[\u4e00-\u9fa5a-zA-Z0-9]+", design_text)
                    extracted_texts.extend(general_words)

                # 3. Extract from "店面标识:"
                store_id_match = re.search(r"店面标识:\s*([^\n\r]+)", raw_response_text)
                if store_id_match:
                    id_text = store_id_match.group(1)
                    quoted_texts = re.findall(r"“([^”]+)”", id_text)
                    extracted_texts.extend(quoted_texts)
                    general_words = re.findall(r"[\u4e00-\u9fa5a-zA-Z0-9]+", id_text)
                    extracted_texts.extend(general_words)

                # 4. General text within Chinese quotes (catch-all for other sections)
                general_quoted_texts = re.findall(r"“([^”]+)”", raw_response_text)
                extracted_texts.extend(general_quoted_texts)

                # Filter out common non-signboard phrases that might be extracted
                filter_phrases = [
                    "分析报告", "店铺名称", "店铺类型", "店铺位置", "整体印象", "详细分析", "总结", "建议",
                    "特点", "潜在优势", "潜在劣势", "招牌设计", "店面标识", "招牌文字内容", "招牌上识别出的文字是",
                    "招牌文字内容为", "无"
                ]
                
                # Clean and filter extracted texts
                for text in extracted_texts:
                    cleaned_text = text.strip()
                    if cleaned_text and all(phrase not in cleaned_text for phrase in filter_phrases):
                        sign_text_elements.append(cleaned_text)
                
                # Remove duplicates and ensure unique elements
                sign_text_elements = list(set(sign_text_elements))
                
                logger.info(f"Intermediate has_signboard: {has_signboard}")
                logger.info(f"Intermediate sign_text_elements: {sign_text_elements}")

                llm_first_pass_result = FirstPassResult(has_signboard=has_signboard, sign_text_elements=sign_text_elements)
                logger.info(f"LLM first-pass result: {llm_first_pass_result.model_dump_json(indent=2)}")
            except Exception as e:
                logger.error(f"LLM first-pass analysis failed: {e}", exc_info=True)
                # Use repr(e) to get a more detailed error message
                return {"shop_sign_detected": False, "reason": f"LLM初步分析失败: {repr(e)}", "details": {}}

            if not llm_first_pass_result.has_signboard:
                logger.warning("LLM first-pass analysis concluded no signboard is present.")
                return {"shop_sign_detected": False, "reason": "LLM初步分析未发现门店招牌", "details": {}}

            candidate_labels = llm_first_pass_result.sign_text_elements
            if not candidate_labels:
                logger.warning("LLM found a signboard but could not extract any text.")
                return {"shop_sign_detected": False, "reason": "LLM初步分析发现招牌但未能提取有效文字", "details": {}}
            
            logger.info(f"LLM identified candidate labels: {candidate_labels}")

            # Stage 2: EasyOCR on the entire image (replacing OWL-ViT)
            logger.info("Starting Stage 2: EasyOCR on the entire image.")
            # ocr_results_full_image = self._easyocr_reader.readtext(np.array(image)) # Commented out
            # ocr_summary = " ".join([text[1] for text in ocr_results_full_image]) # Commented out
            ocr_summary = "OCR step skipped as per user request." # Added dummy summary
            logger.info(f"EasyOCR full image result: '{ocr_summary}'")

            # Prepare for Stage 4: Final LLM Analysis
            shop_sign_images = [] # No specific cropped signs without OWL-ViT
            # We will rely on the full image and OCR summary for final analysis

            # Stage 4: Final LLM Analysis
            logger.info("Starting Stage 4: Final LLM comprehensive analysis.")
            final_image_bytes_list = [image_bytes]

            final_prompt = f"""请根据提供的原始图片、以及OCR识别结果，对门店招牌进行综合分析。请使用中文输出结果。
            第一阶段LLM识别出的招牌文字是: {', '.join(candidate_labels)}
            第二阶段EasyOCR在整张图片上识别出的文字如下：
            {ocr_summary}

            请生成一份详细的门店招牌分析报告，报告中需要包含以下信息：
            1. 招牌是否清晰可读。
            2. 招牌上主要包含哪些信息。
            3. 招牌的风格和类型。
            4. 招牌是否存在异常（例如：破损、遮挡、与实际经营不符等）。
            5. 综合判断该招牌是否符合门店的正常经营状态。
            6. LLM做出判断的详细依据。
            请以自然语言撰写报告，无需遵循特定格式，但请确保包含上述关键信息。"""
            
            try:
                # The `analyze_images` method expects file paths, not bytes.
                # Let's save the bytes to a temporary file.
                with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_image:
                    temp_image.write(image_bytes)
                    temp_image_path = temp_image.name

                raw_response_text = await self._llm_client.analyze_images(
                    [temp_image_path],
                    final_prompt
                )
                
                # Clean up the temporary file
                os.unlink(temp_image_path)

                if not raw_response_text:
                    raise ValueError("LLM returned an empty response for final analysis.")

                # Parse the natural language response
                is_clear_readable = False
                main_info = ""
                style_type = ""
                is_abnormal = False
                overall_status = ""
                reasoning = ""

                # Use regex to find each piece of information
                clear_readable_match = re.search(r"招牌是否清晰可读:\s*\[(是|否)\]", raw_response_text)
                if clear_readable_match:
                    if clear_readable_match.group(1) == "是":
                        is_clear_readable = True
                
                main_info_match = re.search(r"招牌上主要包含哪些信息:\s*\[([^\]]*)\]", raw_response_text)
                if main_info_match:
                    main_info = main_info_match.group(1).strip()

                style_type_match = re.search(r"招牌的风格和类型:\s*\[([^\]]*)\]", raw_response_text)
                if style_type_match:
                    style_type = style_type_match.group(1).strip()

                abnormal_match = re.search(r"招牌是否存在异常:\s*\[(是|否)\]", raw_response_text)
                if abnormal_match:
                    if abnormal_match.group(1) == "是":
                        is_abnormal = True

                overall_status_match = re.search(r"综合判断该招牌是否符合门店的正常经营状态:\s*\[([^\]]*)\]", raw_response_text)
                if overall_status_match:
                    overall_status = overall_status_match.group(1).strip()

                reasoning_match = re.search(r"LLM做出判断的详细依据:\s*(.*)", raw_response_text)
                if reasoning_match:
                    reasoning = reasoning_match.group(1).strip()
                
                llm_analysis_result = ShopSignAnalysisResult(
                    is_clear_readable=is_clear_readable,
                    main_info=main_info,
                    style_type=style_type,
                    is_abnormal=is_abnormal,
                    overall_status=overall_status,
                    reasoning=reasoning
                )
                logger.info(f"Final LLM analysis result: {llm_analysis_result.model_dump_json(indent=2)}")
            except Exception as e:
                logger.error(f"Final LLM analysis failed: {e}", exc_info=True)
                return {"shop_sign_detected": True, "reason": f"LLM最终分析失败: {e}", "detected_signs": [], "llm_analysis": {}}

            return {
                "shop_sign_detected": True,
                "detected_signs": [], # No specific detected signs without OWL-ViT
                "llm_analysis": llm_analysis_result.model_dump()
            }

        except Exception as e:
            logger.error(f"An unexpected error occurred in the main analysis pipeline: {e}", exc_info=True)
            return {"shop_sign_detected": False, "reason": f"处理时发生意外异常: {e}", "details": {}}

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    if 'LLM_CONFIG' not in locals() and 'LLM_CONFIG' not in globals():
        class DummyLLMConfig:
            base_url = "http://127.0.0.1:1234/v1"
            model_name = "google/gemma-3-4b"
            timeout = 60
        LLM_CONFIG = DummyLLMConfig()

    detector = ShopSignDetector()
    
    test_image_path = "/Users/guohongbin/Desktop/731635386955_.pic_hd.jpg"
    
    if os.path.exists(test_image_path):
        with open(test_image_path, 'rb') as f:
            image_bytes = f.read()
        
        print(f"\n--- Analyzing image: {test_image_path} ---")
        import asyncio
        result = asyncio.run(detector.analyze(image_bytes))
        print("--- Analysis Result ---")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        print("-----------------------")
    else:
        print(f"Test image not found: {test_image_path}")
