import exifread
import logging
import io  # 导入io模块
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class ExifReader:
    """
    一个独立的、用于从图像文件中提取EXIF元数据的工具类。
    """

    def __init__(self, file_content: bytes):
        """
        使用文件内容（字节流）初始化读取器。

        :param file_content: 图像文件的字节内容。
        """
        # 将字节流包装成内存文件流，以满足exifread库的要求
        file_stream = io.BytesIO(file_content)
        self.tags = exifread.process_file(file_stream)

    def _get_tag_value(self, tag_keys: list, default: Any = "未知") -> Any:
        """
        按顺序尝试从多个可能的标签键中获取值。

        :param tag_keys: 包含可能标签名称的列表。
        :param default: 如果所有标签都未找到，返回的默认值。
        :return: 找到的标签值或默认值。
        """
        for key in tag_keys:
            if key in self.tags:
                value = self.tags[key].printable.strip()
                if value:
                    return value
        return default

    def get_all_data(self) -> Dict[str, Any]:
        """
        提取所有关键的EXIF信息，并处理GPS坐标。

        :return: 包含设备信息和GPS数据的字典。
        """
        brand = self._get_tag_value(['Image Make', 'EXIF Make', 'Make'])
        model = self._get_tag_value(['Image Model', 'EXIF Model', 'Model'])
        date_time = self._get_tag_value(['EXIF DateTimeOriginal', 'Image DateTime', 'EXIF DateTimeDigitized', 'DateTime'])

        gps_info = self._get_gps_info()

        exif_data = {
            "设备品牌": brand,
            "设备型号": model,
            "拍摄日期": date_time,
            "GPS信息": gps_info,
        }
        return exif_data

    def _get_gps_info(self) -> Optional[Dict[str, Any]]:
        """
        解析并转换GPS相关的EXIF标签。

        :return: 包含经纬度（十进制度）的字典，如果无GPS信息则返回None。
        """
        try:
            lat_value = self.tags.get('GPS GPSLatitude')
            lat_ref = self.tags.get('GPS GPSLatitudeRef')
            lon_value = self.tags.get('GPS GPSLongitude')
            lon_ref = self.tags.get('GPS GPSLongitudeRef')

            if not all([lat_value, lat_ref, lon_value, lon_ref]):
                return None

            # 增加对None的检查，防止在没有有效GPS标签时崩溃
            if lat_value.values and lat_ref.printable and lon_value.values and lon_ref.printable:
                latitude = self._format_coordinate(lat_value.values, lat_ref.printable)
                longitude = self._format_coordinate(lon_value.values, lon_ref.printable)
            else:
                return None

            if latitude is not None and longitude is not None:
                return {
                    "纬度": latitude,
                    "经度": longitude,
                    "原始纬度": str(lat_value),
                    "原始经度": str(lon_value),
                }
        except Exception as e:
            logger.error(f"解析GPS信息时出错: {e}", exc_info=True)
        return None

    def _format_coordinate(self, coordinate: list, ref: str) -> Optional[float]:
        """
        将DMS（度分秒）格式的坐标转换为十进制度。

        :param coordinate: 包含度、分、秒的比率列表。
        :param ref: 方向参考 ('N', 'S', 'E', 'W')。
        :return: 十进制度格式的坐标值，如果转换失败则返回None。
        """
        try:
            degrees = float(coordinate[0].num) / float(coordinate[0].den)
            minutes = float(coordinate[1].num) / float(coordinate[1].den)
            seconds = float(coordinate[2].num) / float(coordinate[2].den)
            
            decimal_degrees = degrees + (minutes / 60.0) + (seconds / 3600.0)

            if ref in ['S', 'W']:
                decimal_degrees = -decimal_degrees
            
            return decimal_degrees
        except (TypeError, IndexError, ZeroDivisionError) as e:
            logger.error(f"坐标转换失败: coord={coordinate}, ref={ref}, error={e}")
            return None

