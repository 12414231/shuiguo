# src/config.py
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    # API Keys
    AMAP_API_KEY = os.getenv('AMAP_API_KEY')
    EAS_SERVICE_TOKEN = os.getenv('EAS_SERVICE_TOKEN')
    EAS_SERVICE_URL = os.getenv('EAS_SERVICE_URL')

    # 模型配置 (适用于您本地部署的模型)
    # 从环境变量读取温度参数，用于控制AI回答的随机性和多样性，降低重复
    # 建议值：0.1 (非常确定) - 1.0 (非常随机)，默认 0.7
    MODEL_TEMPERATURE = float(os.getenv("MODEL_TEMPERATURE", 0.8))
    # 模型名称或路径 (可根据您的实际情况定义)
    MODEL_NAME = os.getenv("MODEL_NAME", "your_local_model_name_or_path")

    # 数据目录
    DATA_DIR = BASE_DIR / "data"
    DOCUMENTS_DIR = DATA_DIR / "documents"
    UPLOAD_DIR = BASE_DIR / "uploads"
    VECTORSTORE_DIR = BASE_DIR / "vectorstore"

    # 嵌入模型路径
    EMBEDDING_MODEL_PATH = os.getenv("EMBEDDING_MODEL_PATH", "./models/bge-large-zh-v1.5")

    # 文档处理参数
    CHUNK_SIZE = 500      # 每个文本块的最大字符数
    CHUNK_OVERLAP = 50    # 相邻文本块之间的重叠字符数

    # 天气API
    WEATHER_API_URL = "https://restapi.amap.com/v3/weather/weatherInfo"
    DEFAULT_CITY_CODE = "101010100"  # 北京


config = Config()