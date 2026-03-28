# GPU算力计算工具 - Dockerfile
# 多阶段构建，优化镜像大小

# 阶段1: 基础环境
FROM python:3.10-slim AS base

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制requirements.txt
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 阶段2: API服务
FROM base AS api

# 设置环境变量
ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1

# 复制源代码
COPY src/ /app/src/

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动API服务
CMD ["uvicorn", "gpu_calculator.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

# 阶段3: Web UI服务
FROM base AS web

# 设置环境变量
ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1

# 复制源代码
COPY src/ /app/src/

# 暴露端口
EXPOSE 8501

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# 启动Streamlit服务
CMD ["streamlit", "run", "gpu_calculator/web/main.py", "--server.port=8501", "--server.address=0.0.0.0"]

# 阶段4: 生产环境（使用Gunicorn）
FROM base AS production

# 设置环境变量
ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1

# 复制源代码
COPY src/ /app/src/

# 暴露端口
EXPOSE 8000

# 安装Gunicorn
RUN pip install gunicorn

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动生产服务器
CMD ["gunicorn", "gpu_calculator.api.main:app", \
     "--workers", "4", \
     "--worker-class", "sync", \
     "--bind", "0.0.0.0:8000", \
     "--access-logfile", "-", \
     "--error-logfile", "-", \
     "--log-level", "info"]

# 默认阶段
FROM api
