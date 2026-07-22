"""
rag/ loader.py 提供了
    build_vector_db(): PDF/TXT 文档 -> 文本块 -> 语义向量 -> 向量数据库
"""

from pathlib import Path  # 用于处理文件夹和文件路径
from langchain_chroma import Chroma  # 用于创建向量数据库
from langchain_community.document_loaders import PyPDFLoader, TextLoader  # 用于读取PDF和TXT文件
from langchain_text_splitters import RecursiveCharacterTextSplitter  # 用于将长文档切分成多个文本块
from config import CHROMA_PATH  # 向量数据库的存储路径
from rag.embedding import DashScopeEmbeddings  # 用于创建提供'文本->语义向量'功能的对象
import os  # 用于读取操作系统的环境变量

if not os.environ.get('bailian_qwen_api'):  #  若读取不到大语言模型的 API Key 环境变量
    print("⚠️警告: bailian_qwen_api 环境变量未设置！请运行: $env:bailian_qwen_api = '你的API密钥'")  # 则发出警告

embedding = DashScopeEmbeddings()  # 提供'文本->语义向量'功能的对象

def build_vector_db(data_dir):  # '生成向量'函数：文档 -> 向量数据库

    # 检测路径
    data_dir = Path(data_dir)  # 将字符串路径改为Path对象
    if not data_dir.exists():  # 若路径不存在
        raise FileNotFoundError(f"目录不存在：{data_dir}")  # 则报错

    docs = []  # 文档对象的列表

    # 读取PDF文档
    for pdf in data_dir.glob("*.pdf"):  # 对目录下的每个PDF文件
        print(f"读取 PDF: {pdf.name}")
        pdf_docs = PyPDFLoader(str(pdf)).load()  # 读取字符串路径下的PDF文档，生成文档对象列表，每页PDF都会生成一个文档对象（文本+引用信息）
        docs.extend(pdf_docs)  # 合并到总文档列表中。注意：是并入到总列表，而非成为总列表的子列表。

    # 读取TXT文档
    for txt in data_dir.glob("*.txt"):  # 遍历目录下所有TXT文件
        print(f"读取 TXT: {txt.name}")  # 输出当前正在读取的TXT文件名
        txt_docs = TextLoader(str(txt), encoding="utf-8").load()  # 读取字符串路径下的TXT文档，生成文档对象列表，通常只包含一个文档对象（文本+引用信息）
        docs.extend(txt_docs)  # 合并到总文档列表中。注意：是并入到总列表，而非成为总列表的子列表。

    # 检测读取到的文档数量
    if len(docs) == 0:  # 若读取不到任何文档
        raise ValueError("data目录中没有找到可读取的文档。")  # 则报错

    # 切割文本块
    print(f"共读取了 {len(docs)} 个文档对象。")  # 输出读取到的文档数量
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)  # 含重叠部分的文本块切割器
    chunks = splitter.split_documents(docs)  # 文档对象列表 -> 文本块列表
    print(f"共切分了 {len(chunks)} 个文本块。")

    # 创建向量数据库
    print("正在建立向量数据库...")
    Chroma.from_documents(documents=chunks, embedding=embedding, persist_directory=CHROMA_PATH)  # 文本块列表 -> 语义向量 -> 向量数据库
    print(f"✅向量数据库已保存到 {CHROMA_PATH}")
