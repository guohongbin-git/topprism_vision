import math

# =============================================================================
# WGS-84 to GCJ-02
# (c) 2013, 2014 David Zhuang
# https://github.com/transform-coordinates/transform-coordinates
# =============================================================================

def _out_of_china(lng: float, lat: float) -> bool:
    """
    判断坐标是否在中国境外。

    :param lng: 经度
    :param lat: 纬度
    :return: 如果在中国境外则返回True，否则返回False。
    """
    return not (73.66 < lng < 135.05 and 3.86 < lat < 53.55)

def _transform_lat(x: float, y: float) -> float:
    """转换纬度"""
    ret = -100.0 + 2.0 * x + 3.0 * y + 0.2 * y * y + 0.1 * x * y + 0.2 * math.sqrt(abs(x))
    ret += (20.0 * math.sin(6.0 * x * math.pi) + 20.0 * math.sin(2.0 * x * math.pi)) * 2.0 / 3.0
    ret += (20.0 * math.sin(y * math.pi) + 40.0 * math.sin(y / 3.0 * math.pi)) * 2.0 / 3.0
    ret += (160.0 * math.sin(y / 12.0 * math.pi) + 320 * math.sin(y * math.pi / 30.0)) * 2.0 / 3.0
    return ret

def _transform_lng(x: float, y: float) -> float:
    """转换经度"""
    ret = 300.0 + x + 2.0 * y + 0.1 * x * x + 0.1 * x * y + 0.1 * math.sqrt(abs(x))
    ret += (20.0 * math.sin(6.0 * x * math.pi) + 20.0 * math.sin(2.0 * x * math.pi)) * 2.0 / 3.0
    ret += (20.0 * math.sin(x * math.pi) + 40.0 * math.sin(x / 3.0 * math.pi)) * 2.0 / 3.0
    ret += (150.0 * math.sin(x / 12.0 * math.pi) + 300.0 * math.sin(x / 30.0 * math.pi)) * 2.0 / 3.0
    return ret

def wgs84_to_gcj02(lng: float, lat: float) -> tuple[float, float]:
    """
    将WGS-84坐标转换为GCJ-02（火星坐标系）。
    高德地图和腾讯地图在中国大陆地区使用的坐标系。

    :param lng: WGS-84经度
    :param lat: WGS-84纬度
    :return: 包含GCJ-02经度和纬度的元组。
    """
    if _out_of_china(lng, lat):
        return lng, lat
    
    a = 6378245.0  # 长半轴
    ee = 0.00669342162296594323  # 扁率

    dlat = _transform_lat(lng - 105.0, lat - 35.0)
    dlng = _transform_lng(lng - 105.0, lat - 35.0)
    radlat = lat / 180.0 * math.pi
    magic = math.sin(radlat)
    magic = 1 - ee * magic * magic
    sqrtmagic = math.sqrt(magic)
    dlat = (dlat * 180.0) / ((a * (1 - ee)) / (magic * sqrtmagic) * math.pi)
    dlng = (dlng * 180.0) / (a / sqrtmagic * math.cos(radlat) * math.pi)
    
    gcj_lat = lat + dlat
    gcj_lng = lng + dlng
    return gcj_lng, gcj_lat

def gcj02_to_wgs84(lng: float, lat: float) -> tuple[float, float]:
    """
    将GCJ-02（火星坐标系）坐标转换为WGS-84。

    :param lng: GCJ-02经度
    :param lat: GCJ-02纬度
    :return: 包含WGS-84经度和纬度的元组。
    """
    if _out_of_china(lng, lat):
        return lng, lat
        
    lng_wgs, lat_wgs = wgs84_to_gcj02(lng, lat)
    return lng * 2 - lng_wgs, lat * 2 - lat_wgs
