"""
rag/ retriever.py 提供了
    search 函数: 提问 -> 语义向量 -> 检索 -> 相关文本块 -> 上下文
"""

from langchain_chroma import Chroma  # Chroma 向量数据库，用于加载本地向量数据库，并进行相似度检索
from rag.embedding import DashScopeEmbeddings  # '向量嵌入'类，用于创建负责'文本->语义向量'的对象
from config import (
    CHROMA_PATH,   # 向量数据库的存储路径
    TOP_K          # 检索返回的文本块数量
  )

embedding = DashScopeEmbeddings()  # 创建向量嵌入对象，负责把文本转换成语义向量
db = Chroma(persist_directory=CHROMA_PATH, embedding_function=embedding)  # 加载路径下的向量数据库，并指定'向量嵌入'对象，供后续检索时使用

def search(query):  # 根据提问，在向量数据库里，检索语义最相似的文本块，并返回这些文本块的文本
    docs = db.similarity_search(query, k=TOP_K)  # 检索与提问语义最相似的 TOP_K 个文本块对象
    context = ""  # 初始化一个空的上下文
    for doc in docs:  # 对于每个检索到的文本块
        context += (doc.page_content + "\n")  # 取出文本内容，拼接到上下文

    return context  # 返回上下文
