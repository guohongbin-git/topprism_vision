# /Users/guohongbin/projects/kangkong1.0/topprism_vision/config/settings.py
import os
import logging
import logging.config
from dotenv import load_dotenv
from logging.handlers import RotatingFileHandler
from pathlib import Path  # 新增导入

# 修改.env加载路径以适应topprism_vision内部位置
# 假设.env文件在项目根目录 /Users/guohongbin/projects/kangkong1.0/
load_dotenv(Path(__file__).parent.parent.parent / '.env', override=True)  # 调整路径

# LLM配置
LLM_CONFIG = {
    "base_url": os.getenv("LLM_BASE_URL"),
    "model_name": os.getenv("LLM_MODEL_NAME", "gemma-3n-e2b-it-mlx"), # 修改模型名称
    "timeout": 120,
    "max_retries": int(os.getenv("MAX_RETRIES", 3)),
    "language": os.getenv("LLM_LANGUAGE", "zh")  # 添加语言配置，默认中文
}

# 添加配置加载日志
logger = logging.getLogger(__name__)
logger.info(f"环境变量加载顺序: .env文件 -> 系统环境变量")
logger.info(f"LLM_BASE_URL原始值: {repr(os.getenv('LLM_BASE_URL'))}")  # 使用repr显示隐藏字符
logger.info(f"LLM_BASE_URL长度: {len(os.getenv('LLM_BASE_URL', ''))}")
logger.info(f"从环境变量加载LLM配置: {LLM_CONFIG}")
logger.info(f"LLM_BASE_URL来源: {os.getenv('LLM_BASE_URL')}")
logger.info(f".env文件路径: {Path(__file__).parent.parent.parent.parent / '.env'}")

# 路径配置
PATH_CONFIG = {
    "input_dir": os.path.join(os.getcwd(), "data/input"),
    "output_dir": os.path.join(os.getcwd(), "data/output"),
    "log_dir": os.path.join(os.getcwd(), "logs")
}

# 确保目录存在
for dir_path in PATH_CONFIG.values():
    os.makedirs(dir_path, exist_ok=True)

# 新增摩尔纹检测配置
MOIRE_CONFIG = {
    "target_width": 640,
    "target_height": 480,
    "high_freq_threshold": 0.05,
    # 将 cv2.INTER_AREA 替换为实际数值 3
    "interpolation_method": 3  # 3 对应 cv2.INTER_AREA
}

# 日志配置
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'level': logging.INFO,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
    },
    'handlers': {
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(PATH_CONFIG['log_dir'], 'app.log'),
            'maxBytes': 1024*1024*5,
            'backupCount': 5,
            'formatter': 'standard',
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
        },
    },
    'loggers': {
        # 配置第三方库日志级别
        'fsevents': {
            'level': logging.INFO,
            'handlers': ['console', 'file'],
            'propagate': False
        },
        # 添加ExifDetector日志配置
        'ExifDetector': {
            'level': logging.WARNING,
            'handlers': ['console', 'file'],
            'propagate': False
        },
        # 配置应用程序日志
        '': {
            'level': logging.INFO,
            'handlers': ['console', 'file'],
        }
    }
}

# 应用日志配置
logging.config.dictConfig(LOGGING_CONFIG)


# 高德地图API配置
AMAP_API_KEY = os.getenv('AMAP_API_KEY', '')  # 从环境变量获取，默认空字符串

# 日志配置
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'level': logging.INFO,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
    },
    'handlers': {
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(PATH_CONFIG['log_dir'], 'app.log'),
            'maxBytes': 1024*1024*5,
            'backupCount': 5,
            'formatter': 'standard',
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
        },
    },
    'loggers': {
        # 配置第三方库日志级别
        'fsevents': {
            'level': logging.INFO,
            'handlers': ['console', 'file'],
            'propagate': False
        },
        # 添加高德地图日志器
        'src.utils.amap_map': {
            'level': logging.DEBUG,
            'handlers': ['console', 'file'],
            'propagate': False
        },
        # 添加LLM客户端日志配置
        'src.utils.llm_client': {
            'level': logging.DEBUG,
            'handlers': ['console', 'file'],
            'propagate': False
        },
        # 配置应用程序日志
        '': {
            'level': logging.INFO,
            'handlers': ['console', 'file'],
        }
    }
}

# 添加配置聚合出口
class Settings:
    LLM_CONFIG = LLM_CONFIG
    PATH_CONFIG = PATH_CONFIG
    MOIRE_CONFIG = MOIRE_CONFIG
    LOGGING_CONFIG = LOGGING_CONFIG
    AMAP_API_KEY = AMAP_API_KEY
    LOGGING = LOGGING

settings = Settings()
logging.config.dictConfig(LOGGING)
