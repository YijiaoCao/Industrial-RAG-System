# Dockerfile

# Python基础镜像
FROM python:3.10-slim

# 工作目录
WORKDIR /app

# 复制项目
COPY . .

# 安装依赖
RUN pip install -r requirements.txt

# 暴露端口
EXPOSE 8000

# 启动FastAPI
CMD [
    "uvicorn",
    "api.main:app",
    "--host",
    "0.0.0.0",
    "--port",
    "8000"
]