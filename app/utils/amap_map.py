import requests
import logging
import os  # 新增：导入os模块处理文件路径
from config.settings import settings

logger = logging.getLogger(__name__)

class AMapPOISearch:
    def __init__(self):
        self.api_key = settings.AMAP_API_KEY
        if not self.api_key:
            raise ValueError("高德地图API密钥未配置，请在settings.py中设置AMAP_API_KEY")
        self.base_url = "https://restapi.amap.com/v5/place/around"
        self.detail_url = "https://restapi.amap.com/v5/place/detail"
        # 新增：图片保存目录
        self.image_save_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "amap_images")
        os.makedirs(self.image_save_dir, exist_ok=True)

    # 新增：图片下载方法
    def download_image(self, url, poi_id, image_index):
        """下载图片并返回本地路径"""
        try:
            # 生成唯一文件名（POI ID + 图片索引）
            filename = f"{poi_id}_{image_index}.jpg"
            filepath = os.path.join(self.image_save_dir, filename)

            # 避免重复下载
            if os.path.exists(filepath):
                logger.info(f"图片已存在，跳过下载: {filepath}")
                return filepath

            # 下载图片
            response = requests.get(url, stream=True, timeout=10)
            response.raise_for_status()

            # 保存图片
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            logger.info(f"图片下载成功: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"图片下载失败: {str(e)}")
            return None

    def get_poi_detail(self, poi_id):
        """
        调用高德V5 POI详情接口获取POI详细信息
        :param poi_id: POI的唯一ID
        :return: 包含详细信息的字典，包括photos字段
        """
        params = {
            "key": self.api_key,
            "id": poi_id,
            "output": "json",
            "extensions": "all",
            "show_fields": "photos"  # 添加show_fields参数指定返回photos字段
        }

        try:
            response = requests.get(self.detail_url, params=params)
            response.raise_for_status()
            result = response.json()
            logger.debug(f"POI详情接口响应: {result}")

            if result.get("status") != "1":
                logger.error(f"POI详情获取失败: {result.get('info')}")
                return None
            return result.get("pois", [{}])[0] if result.get("pois") else {}
        except requests.exceptions.RequestException as e:
            logger.error(f"POI详情请求异常: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"POI详情处理异常: {str(e)}")
            return None

    def search_nearby(self, longitude, latitude, keyword, radius=1000, page_size=20):
        """
        搜索指定坐标附近的POI
        :param longitude: 经度（GCJ02坐标系）
        :param latitude: 纬度（GCJ02坐标系）
        :param keyword: 搜索关键词
        :param radius: 搜索半径，单位米，默认1000米
        :param page_size: 每页结果数，默认20
        :return: POI搜索结果列表，包含photos字段（title和url）
        """
        params = {
            "key": self.api_key,
            "location": f"{longitude},{latitude}",
            "keywords": keyword,
            "radius": radius,
            "page_size": page_size,
            "output": "json",
            "extensions": "all"  # 添加extensions参数获取详细信息
        }

        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            result = response.json()
            
            # 打印完整响应信息到控制台
            print("高德API完整响应:\n", result)
            logger.debug(f"高德API完整响应: {result}")

            if result.get("status") != "1":
                logger.error(f"高德POI搜索失败: {result.get('info')}")
                return []

            # 处理POI结果，提取照片信息
            pois = result.get("pois", [])
            for poi in pois:
                # 调用详情接口获取完整信息
                poi_id = poi.get("id")
                if poi_id:
                    detail = self.get_poi_detail(poi_id)
                    if detail:
                        # 提取并格式化photos字段
                        raw_photos = detail.get("photos", [])
                        formatted_photos = []
                        for i, photo in enumerate(raw_photos):
                            title = photo.get("title", "")
                            url = photo.get("url", "")
                            # 新增：下载图片并获取本地路径
                            local_path = self.download_image(url, poi_id, i) if url else None
                            formatted_photos.append({
                                "title": title,
                                "url": url,
                                "local_path": local_path  # 新增：本地路径字段
                            })
                        poi["photos"] = formatted_photos
                else:
                    poi["photos"] = []

            return pois

        except requests.exceptions.RequestException as e:
            logger.error(f"高德POI搜索请求异常: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"高德POI搜索处理异常: {str(e)}")
            return []