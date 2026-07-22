% README.md

# Industrial RAG System v1.0.0 - 智能问答系统
## 概括
```
基于 **Retrieval-Augmented Generation（检索增强生成）** 的知识库问答系统。

系统通过：
- 文档解析（Document Loading）
- 文本切分（Chunking）
- 语义嵌入（Embedding）
- 向量数据库检索（Vector Retrieval）
- 大语言模型生成（LLM Generation）

实现企业私有知识增强问答。
```
## 吸收线 / Ingestion Pipeline（后端，离线）：文档 -> 文本块 -> 向量 -> 向量数据库
```
vector_db = rag/ loader.py: build_vector_db( data )		# 将文档构建为向量数据库（仅建立一次）
	docs = load( data )									# 读取文档
	chunks = split( docs )								# 滚动窗口 + 重叠切块
	vectors = embed( chunks )							# 将文本块转换为语义向量
	vector_db.save( chunks, vectors )					# 储存到向量数据库：文本块 + 语义向量 + 描述信息（metadata）
```
## 问答器（前端，在线）：提问 -> 回答
```
templates/ index.html					# 网页：问答器
	query = user_input(  )				# 输入提问
	answer = api / main.py( query )		# 通过 HTTP 调用 FastAPI 接口，并返回回答
	render( answer )					# 显示回答
```
## 推理线 / Inference Pipeline（后端，在线）：提问 -> 向量 -> 相似检索 -> 上下文 -> 提示 -> 大语言模型 -> 回答
```
answer = api/ main.py( query )									# FastAPI 接收到请求后，执行问答流程
	context = rag/ retriever.py: search( query )				# 根据提问，检索最相关文本块，并合并成上下文
		query_vec = embed( query )								# 将提问嵌入为语义向量
		topk_chunks = vector_db.search( query_vec, top_k=K )	# 根据向量相似度检索 Top-K 个相关文本块
		context = merge( topk_chunks )							# 将检索到的K个文本块组合为上下文
	prompt = rag/ generator.py: build_prompt( query, context )	# 合成为提示：上下文 + 提问 + 指令
	answer = rag/ generator.py: generate( prompt )				# 将提示输入给大语言模型，生成回答
```
## 技术栈
```
前端：HTML、CSS、JavaScript
后端：FastAPI、LangChain、ChromaDB
模型：DashScope嵌入模型、千问Turbo大语言模型
部署：Docker
```
## 文件汇总
```
api/
	main.py							# 接收前端提问，调度后端的问答流程
data/								# 上传的文档
	各种 PDF / TXT / DOCX 文档
rag/
	embedding.py
		DashScopeEmbeddings 		# 类：提供“文本 -> 语义向量”的方法
	loader.py
		build_vector_db( )			# 将文档构建为向量数据库
	retriever.py
		search( )					# 根据提问，检索最相关文本块，并合并成上下文
	generator.py
		build_prompt( )				# 将上下文和提问合成为提示：上下文 + 提问 + 指令
		generate( )					# 将提示输入给大语言模型，生成回答
templates/
	index.html						# 网页：问答器
vector_db/
	Chroma数据库文件				 # 向量数据库：文本块 + 语义向量 + 引用信息
config.py							# 项目配置：向量嵌入模型、大语言模型、API Key、Chroma 路径、Chunk 大小、Top-K 数量
Dockerfile							# 构建镜像
README.md							# 说明
requirements.txt					# 需导入的各种Python包
```
## 本地的测试案例

选择/确认虚拟环境  
VS Code：搜索框中输入 "> Python: Select Interpreter" 并选中  
Pycharm：

在编辑器的终端里输入  
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

或在前面加上路径  
C:\ProgramData\miniconda3\envs\industrial-rag\python.exe -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

等一下，再打开浏览器：  
http://localhost:8000

终止：在编辑器的终端里点击光标，并同时按下Ctrl键和C键

## 服务器上的测试案例

用户登录  
sudo -i

进入项目文件夹  
cd /root/py-industrial_rag_v1

激活虚拟环境  
source venv/bin/activate

检查SDK是否齐全  
pip install -r requirements.txt

开启程序  
uvicorn api.main:app --host 0.0.0.0 --port 8000

浏览器里输入  
http://47.95.245.113:8000

## 在服务器上永久运行案例

用户登录  
sudo -i

进入项目文件夹  
cd /root/py-industrial_rag_v1

激活虚拟环境  
source venv/bin/activate

重新加载 systemd 配置文件（修改 .service 文件后必须执行）  
sudo systemctl daemon-reload

重启 Industrial RAG 服务（修改 Python 代码或配置后执行）  
sudo systemctl restart industrial-rag

查看服务运行状态（确认是否正常运行）  
sudo systemctl status industrial-rag

查看状态  
sudo systemctl status industrial-rag

重启  
sudo systemctl restart industrial-rag

启动  
sudo systemctl start industrial-rag

停止  
sudo systemctl stop industrial-rag

设置开机自动启动（只需执行一次）  
sudo systemctl enable industrial-rag

取消开机自动启动  
sudo systemctl disable industrial-rag

查看最近一百行日志  
sudo journalctl -u industrial-rag -n 100

实时查看日志（类似 tail -f）  
sudo journalctl -u industrial-rag -f

查看实时日志（非常有用）  
sudo journalctl -u industrial-rag -f

查看最近日志  
sudo journalctl -u industrial-rag -n 100
