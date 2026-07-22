"""
rag/ generator.py 提供了
    build_prompt(): 上下文 + 提问 + 指令 -> 提示
    generate(): 提示 -> 大语言模型 -> 回答
"""

from openai import OpenAI  # OpenAI 官方 SDK，用于调用兼容 OpenAI API 的大语言模型服务
from config import API_KEY  # 大语言模型服务的 API Key

llm = OpenAI(api_key=API_KEY, base_url=("https://dashscope.aliyuncs.com/compatible-mode/v1"))  # 创建大语言模型客户端，当前使用阿里云百炼兼容 OpenAI API

def build_prompt(query, context):  # 构建提示：上下文 + 提问 + 指令
    prompt = f"""
        【资料】
        
        {context}
        
        ----------
        
        【提问】
        
        {query}

        ----------
        
        你是一名工业设备专家。请依据资料回答问题，要求：优先依据资料回答。不要编造资料。使用工程化表达。
    """

    return prompt

def generate(prompt):  # 根据提示，调用大语言模型生成回答
    response = llm.chat.completions.create(model="qwen-turbo", messages=[{"role": "user", "content": prompt}])  # 向大语言模型发送请求，获取响应

    return response.choices[0].message.content  # 从响应中，提取回答文本
