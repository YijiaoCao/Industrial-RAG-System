'''
rag/ embedding.py 提供了：
    DashScopeEmbeddings 类
        生成的对象：
            符合 LangChain Embedding 接口规范
            可供 Chroma 向量数据库调用
        生成的对象提供了：
            文本块 Embedding 方法：
                文本块 -> 语义向量
            提问 Embedding 方法：
                提问 -> 语义向量
'''

import os  # 用于读取环境变量
from typing import List  # 用于标注列表类型
from langchain_core.embeddings import Embeddings  # 导入 LangChain Embedding 抽象类，它规定了必要的方法
import dashscope  # 阿里云-百炼的 Python SDK
from dashscope import TextEmbedding  # 调用百炼 Embedding API：文本块 -> 包含语义向量的HTTP响应

class DashScopeEmbeddings(Embeddings):

    '''
    继承了 LangChain 的 Embedding 抽象类
    生成的对象：
        符合 LangChain Embedding 接口规范
        可供 Chroma 向量数据库调用
    生成的对象提供了：
        文本块 Embedding 方法：
            文本块 -> 语义向量
        提问 Embedding 方法：
            提问 -> 语义向量
    '''
    
    def __init__(self, api_key: str = None, model: str = "text-embedding-v1"):  # 初始化Embedding对象，设置API-Key和Embedding模型
        self.api_key = api_key or os.environ.get('bailian_qwen_api')
        dashscope.api_key = self.api_key
        self.model = model
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:  # 文档的Embedding：文本块列表 -> 语义向量列表
        embeddings = []  # 多个文本块对应的语义向量列表
        for text in texts:  # 对于每个文本块
            resp = TextEmbedding.call(model=self.model, input=text)  # 文本块 -> 包含语义向量的HTTP响应
            if resp.status_code == 200:  # 若HTTP响应的状态码是200（表示成功）
                embeddings.append(resp.output['embeddings'][0]['embedding']) # 从HTTP响应中提取语义向量，添加到向量列表中
            else:
                raise Exception(f"文档Embedding失败: {resp.message}")  # 报错
            
        return embeddings  # 返回向量列表

    def embed_query(self, text: str) -> List[float]:  # 提问的Embedding：提问 -> 语义向量
        resp = TextEmbedding.call(model=self.model, input=text)  # 提问 -> 包含语义向量的HTTP响应
        if resp.status_code == 200:  # 若HTTP响应的状态码是200（表示成功）
            return resp.output['embeddings'][0]['embedding']  # 从HTTP响应中，提取语义向量，作为返回
        else:
            raise Exception(f"提问Embedding失败: {resp.message}")  # 报错
