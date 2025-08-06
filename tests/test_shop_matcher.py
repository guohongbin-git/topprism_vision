import unittest
from unittest.mock import patch, MagicMock, AsyncMock
import os
import json
import asyncio

# 确保可以正确导入待测试的模块
from topprism_vision.app.shop_matcher import ShopMatcher

class TestShopMatcher(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        # 模拟 LLM_CONFIG，因为 ShopMatcher 初始化时会用到
        self.mock_llm_config = {
            "base_url": "http://mock_llm_url",
            "model_name": "mock_model",
            "timeout": 10
        }
        # 使用 patch.dict 来临时修改模块级别的 LLM_CONFIG
        self.llm_config_patcher = patch('topprism_vision.config.settings.LLM_CONFIG', self.mock_llm_config)
        self.llm_config_patcher.start()

        self.shop_matcher = ShopMatcher()

    def tearDown(self):
        # 停止 patcher
        self.llm_config_patcher.stop()

    @patch('topprism_vision.app.core.exif_reader.ExifReader')
    @patch('topprism_vision.app.core.shopsign_detector.ShopSignDetector')
    @patch('topprism_vision.utils.amap_map.AMapPOISearch')
    @patch('topprism_vision.utils.llm_client.LLMClient')
    @patch('topprism_vision.utils.coordinate_utils.wgs84_to_gcj02')
    @patch('os.path.exists', return_value=True) # 模拟图片路径存在
    @patch('builtins.open', new_callable=MagicMock) # 模拟文件写入
    async def test_match_shop_success(self, mock_open, mock_os_exists, mock_wgs84_to_gcj02, mock_llm_client, mock_amap_search, mock_shopsign_detector, mock_exif_reader):
        # Mock ExifReader
        mock_exif_instance = mock_exif_reader.return_value
        mock_exif_instance.get_all_data.return_value = {
            'GPS信息': {
                '纬度': 10.0,
                '经度': 20.0
            }
        }

        # Mock coordinate_utils
        mock_wgs84_to_gcj02.return_value = (10.1, 20.1) # gcj_lat, gcj_lon

        # Mock ShopSignDetector
        mock_shopsign_detector_instance = mock_shopsign_detector.return_value
        mock_shopsign_detector_instance.analyze = AsyncMock(return_value={
            "shop_sign_detected": True,
            "llm_analysis": {"main_info": "门店名称：测试门店"}
        })

        # Mock AMapPOISearch
        mock_amap_search_instance = mock_amap_search.return_value
        mock_amap_search_instance.search_nearby.return_value = [
            {"name": "POI1", "location": "20.2,10.2", "photos": [{"local_path": "/mock/path/to/poi_image.jpg"}]}
        ]

        # Mock LLMClient
        mock_llm_client_instance = mock_llm_client.return_value
        mock_llm_client_instance.analyze_images = AsyncMock(return_value=json.dumps({"analysis": "LLM分析结果"}))

        image_bytes = b"dummy_image_bytes"
        original_filename = "dummy_original.jpg"
        result = await self.shop_matcher.match_shop(image_bytes, original_filename)

        self.assertIsNotNone(result)
        self.assertNotIn("error", result)
        self.assertEqual(result["match_result"], {"analysis": "LLM分析结果"})
        self.assertEqual(result["poi_results"][0]["name"], "POI1")
        self.assertEqual(result["gcj_lat"], 10.1)
        self.assertEqual(result["gcj_lon"], 20.1)
        self.assertIn("/mock/path/to/poi_image.jpg", result["amap_image_paths"])
        self.assertEqual(result["poi_coordinates"], [(10.2, 20.2, 'POI1')])
        mock_shopsign_detector_instance.analyze.assert_awaited_once_with(image_bytes)
        mock_llm_client_instance.analyze_images.assert_awaited_once()

    @patch('topprism_vision.app.core.exif_reader.ExifReader')
    async def test_match_shop_no_gps_info(self, mock_exif_reader):
        mock_exif_instance = mock_exif_reader.return_value
        mock_exif_instance.get_all_data.return_value = {}

        image_bytes = b"dummy_image_bytes"
        original_filename = "dummy_original.jpg"
        result = await self.shop_matcher.match_shop(image_bytes, original_filename)
        self.assertIn("error", result)
        self.assertEqual(result["error"], "未找到有效的GPS信息")

    @patch('topprism_vision.app.core.exif_reader.ExifReader')
    @patch('topprism_vision.app.core.shopsign_detector.ShopSignDetector')
    async def test_match_shop_no_shopsign_detected(self, mock_shopsign_detector, mock_exif_reader):
        mock_exif_instance = mock_exif_reader.return_value
        mock_exif_instance.get_all_data.return_value = {
            'GPS信息': {
                '纬度': 10.0,
                '经度': 20.0
            }
        }
        mock_shopsign_detector_instance = mock_shopsign_detector.return_value
        mock_shopsign_detector_instance.analyze = AsyncMock(return_value={
            "shop_sign_detected": False
        })

        image_bytes = b"dummy_image_bytes"
        original_filename = "dummy_original.jpg"
        result = await self.shop_matcher.match_shop(image_bytes, original_filename)
        self.assertIn("error", result)
        self.assertEqual(result["error"], "未检测到门店招牌，无法进行POI匹配")

    @patch('topprism_vision.app.core.exif_reader.ExifReader')
    @patch('topprism_vision.app.core.shopsign_detector.ShopSignDetector')
    async def test_match_shop_no_shop_name_extracted(self, mock_shopsign_detector, mock_exif_reader):
        mock_exif_instance = mock_exif_reader.return_value
        mock_exif_instance.get_all_data.return_value = {
            'GPS信息': {
                '纬度': 10.0,
                '经度': 20.0
            }
        }
        mock_shopsign_detector_instance = mock_shopsign_detector.return_value
        mock_shopsign_detector_instance.analyze = AsyncMock(return_value={
            "shop_sign_detected": True,
            "llm_analysis": {"main_info": ""} # Empty main_info
        })

        image_bytes = b"dummy_image_bytes"
        original_filename = "dummy_original.jpg"
        result = await self.shop_matcher.match_shop(image_bytes, original_filename)
        self.assertIn("error", result)
        self.assertEqual(result["error"], "未能从招牌分析结果中提取到门店名称，无法进行POI匹配")

    @patch('topprism_vision.app.core.exif_reader.ExifReader')
    @patch('topprism_vision.app.core.shopsign_detector.ShopSignDetector')
    @patch('topprism_vision.utils.amap_map.AMapPOISearch')
    @patch('topprism_vision.utils.coordinate_utils.wgs84_to_gcj02')
    async def test_match_shop_no_poi_results(self, mock_wgs84_to_gcj02, mock_amap_search, mock_shopsign_detector, mock_exif_reader):
        mock_exif_instance = mock_exif_reader.return_value
        mock_exif_instance.get_all_data.return_value = {
            'GPS信息': {
                '纬度': 10.0,
                '经度': 20.0
            }
        }
        mock_wgs84_to_gcj02.return_value = (10.1, 20.1)
        mock_shopsign_detector_instance = mock_shopsign_detector.return_value
        mock_shopsign_detector_instance.analyze = AsyncMock(return_value={
            "shop_sign_detected": True,
            "llm_analysis": {"main_info": "门店名称：测试门店"}
        })

        mock_amap_search_instance = mock_amap_search.return_value
        mock_amap_search_instance.search_nearby.return_value = []

        image_bytes = b"dummy_image_bytes"
        original_filename = "dummy_original.jpg"
        result = await self.shop_matcher.match_shop(image_bytes, original_filename)
        self.assertIn("error", result)
        self.assertEqual(result["error"], "未搜索到匹配的POI结果")

    @patch('topprism_vision.app.core.exif_reader.ExifReader')
    @patch('topprism_vision.app.core.shopsign_detector.ShopSignDetector')
    @patch('topprism_vision.utils.amap_map.AMapPOISearch')
    @patch('topprism_vision.utils.llm_client.LLMClient')
    @patch('topprism_vision.utils.coordinate_utils.wgs84_to_gcj02')
    @patch('os.path.exists', return_value=True) # 模拟图片路径存在
    @patch('builtins.open', new_callable=MagicMock) # 模拟文件写入
    async def test_match_shop_llm_error(self, mock_open, mock_os_exists, mock_wgs84_to_gcj02, mock_llm_client, mock_amap_search, mock_shopsign_detector, mock_exif_reader):
        mock_exif_instance = mock_exif_reader.return_value
        mock_exif_instance.get_all_data.return_value = {
            'GPS信息': {
                '纬度': 10.0,
                '经度': 20.0
            }
        }
        mock_wgs84_to_gcj02.return_value = (10.1, 20.1)
        mock_shopsign_detector_instance = mock_shopsign_detector.return_value
        mock_shopsign_detector_instance.analyze = AsyncMock(return_value={
            "shop_sign_detected": True,
            "llm_analysis": {"main_info": "门店名称：测试门店"}
        })
        mock_amap_search_instance = mock_amap_search.return_value
        mock_amap_search_instance.search_nearby.return_value = [
            {"name": "POI1", "location": "20.2,10.2", "photos": []}
        ]

        mock_llm_client_instance = mock_llm_client.return_value
        mock_llm_client_instance.analyze_images = AsyncMock(return_value="invalid json response") # 模拟LLM返回无效JSON

        image_bytes = b"dummy_image_bytes"
        original_filename = "dummy_original.jpg"
        result = await self.shop_matcher.match_shop(image_bytes, original_filename)
        self.assertIn("error", result)
        self.assertIn("LLM返回结果格式错误", result["error"])

    @patch('topprism_vision.app.core.exif_reader.ExifReader')
    async def test_match_shop_general_exception(self, mock_exif_reader):
        mock_exif_reader.side_effect = Exception("模拟通用错误")

        image_bytes = b"dummy_image_bytes"
        original_filename = "dummy_original.jpg"
        result = await self.shop_matcher.match_shop(image_bytes, original_filename)
        self.assertIn("error", result)
        self.assertIn("门店匹配失败", result["error"])
        self.assertIn("模拟通用错误", result["error"])

if __name__ == '__main__':
    unittest.main()
