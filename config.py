# config.py

import os

API_KEY = os.getenv("bailian_qwen_api")  # 从环境变量中读取阿里云百炼的 API key

if API_KEY is None:
    raise RuntimeError("环境变量 bailian_qwen_api 未设置！")

CHROMA_PATH = "./vector_db"  # 向量数据库的存储路径

TOP_K = 3  # 从向量数据库中检索的文本块数量
