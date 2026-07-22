'''
api/ main.py 提供了FastAPI接口层, 负责：
    接收网页端用户提问
    调用 rag/ retriever.py :  提问 -> 语义向量 -> 检索 -> 相关文本块 -> 上下文
    调用 rag/ generator.py :  上下文 + 提问 + 指令 -> 提示 -> 大语言模型 -> 回答
    将回答返回给网页端
'''

from fastapi import (
    FastAPI,  # 创建Web应用：注册HTTP接口，根据HTTP请求调用Python函数，并返回HTTP响应
    Request   # FastAPI封装的HTTP请求对象类型，包含请求方法、路径、请求头、Query参数、Cookie等信息
)
from pydantic import BaseModel  # 自动检查HTTP请求中的JSON数据格式
from fastapi.responses import HTMLResponse  # 指定HTTP响应类型为HTML网页
from fastapi.templating import Jinja2Templates  # 用于创建HTML模板管理器：加载templates目录下的HTML文件
import rag.retriever  # 提问 -> 检索相关文本块 -> 上下文
import rag.generator  # 提问 + 上下文 + 指令 -> 提示 -> 大语言模型 -> 回答

app = FastAPI()  # 创建FastAPI应用对象：注册HTTP接口，处理HTTP请求
templates = Jinja2Templates(directory="templates")  # 创建Jinja2网页模板管理器：用于加载templates目录下的HTML模板

# 规定提问格式
class QueryRequest(BaseModel):  # 定义HTTP请求中JSON的数据结构，并由BaseModel自动验证
    query: str  # 规定JSON里的query项必须是字符串类型

# 访问首页
@app.get("/", response_class=HTMLResponse)  # HTTP GET的FastAPI接口：当HTTP根路径"/"被访问时，执行下面的home函数，并指定HTTP响应类型为HTML网页
async def home(request: Request):  
    '''
    FastAPI解析HTTP请求, 并封装为Request类型对象, 传给参数request。首页通常没有 HTTP Body 中的JSON数据, 因此无需BaseModel验证
    async异步: 函数等待网络或磁盘等耗时操作时, 先挂起, CPU可先处理其他请求, 等待完成后再继续执行此函数。
    '''
    return templates.TemplateResponse(request, "index.html")  # 使用Jinja2加载templates/index.html，生成HTML响应，并返回给浏览器

# 问答流程
@app.post("/diagnose")  # FastAPI: 当HTTP路径 "/diagnose" 被访问时，执行下面的python函数
async def diagnose(req: QueryRequest):  # FastAPI解析HTTP请求中的JSON, 根据QueryRequest创建并验证对象, 再传给参数req
    context = rag.retriever.search(req.query)  # 提问 -> 语义向量 -> 检索 -> 相关文本块 -> 上下文
    prompt = rag.generator.build_prompt(req.query, context)  # 提问 + 上下文 + 指令 -> 提示
    answer = rag.generator.generate(prompt)  # 提示 -> 大语言模型 -> 回答

    return {"answer": answer, "context": context}  # FastAPI自动将Python字典封装为HTTP响应中的JSON，并返回给浏览器
