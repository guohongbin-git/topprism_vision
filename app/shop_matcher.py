import os
import json
import logging
import re # 用于从LLM分析结果中提取门店名称

from topprism_vision.app.core.exif_reader import ExifReader
from topprism_vision.app.core.shopsign_detector import ShopSignDetector
from topprism_vision.app.utils.coordinate_utils import wgs84_to_gcj02
from topprism_vision.app.utils.amap_map import AMapPOISearch
from topprism_vision.app.utils.llm_client import LLMClient
from topprism_vision.app.utils.json_utils import JSONProcessor
from topprism_vision.config.settings import LLM_CONFIG

logger = logging.getLogger(__name__)

class ShopMatcher:
    def __init__(self):
        """
        初始化ShopMatcher。
        """
        # ShopMatcher不再需要cache_dir，因为门店名称直接从ShopSignDetector获取
        self.llm_client = LLMClient(
            base_url=LLM_CONFIG["base_url"],
            model_name=LLM_CONFIG["model_name"],
            timeout=LLM_CONFIG["timeout"]
        )
        self.shopsign_detector = ShopSignDetector() # 初始化门店招牌检测器

    async def match_shop(self, image_bytes: bytes, original_filename: str) -> dict:
        """
        执行门店匹配的核心逻辑。
        设计文档 2. 核心流程。
        :param image_bytes: 上传图片的字节流。
        :param original_filename: 原始图片的文件名（用于日志或未来可能的缓存）。
        :return: 包含匹配结果、POI信息、图片路径等数据的字典，或包含错误信息的字典。
        """
        try:
            # 2.1 EXIF信息提取与坐标转换
            exif_reader = ExifReader(file_content=image_bytes)
            exif_data = exif_reader.get_all_data()

            gps_info = exif_data.get('GPS信息', {})
            if not (gps_info and '纬度' in gps_info and '经度' in gps_info):
                return {"error": "未找到有效的GPS信息"}

            lat = gps_info['纬度']
            lon = gps_info['经度']

            gcj_lat, gcj_lon = wgs84_to_gcj02(lon, lat) # 注意：wgs84_to_gcj02 期望 (lon, lat)

            # 2.2 门店名称获取 (通过ShopSignDetector)
            shopsign_analysis_result = await self.shopsign_detector.analyze(image_bytes)
            
            if not shopsign_analysis_result.get("shop_sign_detected"):
                return {"error": "未检测到门店招牌，无法进行POI匹配"}

            llm_analysis = shopsign_analysis_result.get("llm_analysis", {})
            shop_name_raw = llm_analysis.get("main_info", "")
            
            # 从main_info中提取门店名称，可能需要更复杂的逻辑
            # 暂时简单处理：假设main_info就是门店名称或者包含门店名称
            # 实际应用中可能需要LLM的结构化输出或者更智能的文本解析
            shop_name = shop_name_raw.split('：')[-1].strip() if '：' in shop_name_raw else shop_name_raw.strip()
            
            if not shop_name:
                return {"error": "未能从招牌分析结果中提取到门店名称，无法进行POI匹配"}

            # 2.3 高德POI搜索
            amap_search = AMapPOISearch()
            poi_results = amap_search.search_nearby(
                longitude=gcj_lon,
                latitude=gcj_lat,
                keyword=shop_name,
                radius=1000  # 搜索半径1000米
            )

            if not poi_results:
                return {"error": "未搜索到匹配的POI结果"}

            # 2.4 POI图片与信息提取
            amap_image_paths = []
            for poi in poi_results:
                if 'photos' in poi:
                    for photo in poi['photos']:
                        local_path = photo.get('local_path')
                        # 检查local_path是否存在且文件真实存在
                        if local_path and os.path.exists(local_path):
                            amap_image_paths.append(local_path)
                        else:
                            logger.warning(f"跳过无效POI图片路径或图片不存在: {local_path}")

            poi_coordinates = []
            for poi in poi_results:
                location = poi.get('location', '')
                name = poi.get('name', '未知POI')
                if location:
                    lon_str, lat_str = location.split(',')
                    try:
                        poi_coordinates.append((float(lat_str), float(lon_str), name))
                    except ValueError as e:
                        logger.error(f"解析POI坐标失败: {location} - {e}")

            # 2.5 LLM综合分析与匹配
            # 注意：这里LLMClient.analyze_images需要图片路径，而不是字节流
            # 如果原始图片需要传递给LLM，需要先保存到临时文件
            # 考虑到LLMClient.analyze_images的实现，它可能内部处理了bytes或path
            # 假设LLMClient.analyze_images可以处理bytes
            # 如果不能，这里需要将image_bytes保存到临时文件，然后传递路径
            
            # 暂时将原始图片路径设置为一个占位符，因为我们现在只有bytes
            # 实际使用时，如果LLM需要文件路径，需要将image_bytes保存到临时文件
            # 或者修改LLMClient.analyze_images使其接受bytes
            # 鉴于LLMClient.analyze_images的定义，它接受的是image_bytes
            # 所以这里直接传递image_bytes是正确的
            
            # 构造LLM提示词
            prompt = f"""请根据以下信息完成门店综合分析（需结合原始图片和高德POI图片进行视觉对比）：
            1. 门店招牌分析：请判断门店招牌的大致宽度（例如：1-2米、2-3米、3米以上）
            2. 营业状态判断：根据门店外观、灯光、陈列等视觉线索，判断门店是否正常营业
            3. 商品适配分析：基于门店的环境特征、内部陈列、名称含义及地理位置，分析该门店最适合售卖的商品类型

            分析依据信息：
            门店名称：{shop_name!r}
            GPS坐标：{gcj_lat!r},{gcj_lon!r}
            POI搜索结果：{poi_results!r}
            高德POI图片路径：{amap_image_paths!r}

            请提供结构化分析结果，每个分析点需包含判断依据和结论。"""

            # LLMClient.analyze_images 接受的是 list[bytes] 或 list[str] (路径)
            # 这里我们有原始图片的bytes和高德图片的路径
            # 需要统一处理，或者LLMClient.analyze_images支持混合类型
            # 假设LLMClient.analyze_images可以处理bytes和路径的混合列表
            # 或者，为了简化，我们只传递原始图片的bytes和高德图片的bytes（如果能获取到）
            # 鉴于amap_map.py中的download_image返回的是local_path，这里传递路径是合理的
            # 所以，我们需要将原始图片的bytes保存到临时文件，然后传递路径
            
            # 临时保存原始图片，以便LLMClient.analyze_images可以读取
            temp_image_path = os.path.join(os.getcwd(), f"temp_{original_filename}")
            with open(temp_image_path, 'wb') as f:
                f.write(image_bytes)

            image_paths_for_llm = [temp_image_path] + amap_image_paths
            llm_response = await self.llm_client.analyze_images(image_paths_for_llm, prompt)
            
            # 清理临时文件
            os.remove(temp_image_path)

            # LLM返回结果可能是字符串，需要解析为JSON
            try:
                match_result = json.loads(llm_response)
            except json.JSONDecodeError as e:
                logger.error(f"LLM返回结果格式错误，无法解析为JSON: {e}")
                return {"error": f"LLM返回结果格式错误: {str(e)}"}

            return {
                "match_result": match_result,
                "poi_results": poi_results,
                "original_image_path": temp_image_path, # 返回临时路径，前端可能需要
                "amap_image_paths": amap_image_paths,
                "poi_coordinates": poi_coordinates,
                "gcj_lat": gcj_lat,
                "gcj_lon": gcj_lon
            }

        except Exception as e:
            logger.error(f"门店匹配过程中发生未预期错误: {str(e)}", exc_info=True)
            return {"error": f"门店匹配失败: {str(e)}"}