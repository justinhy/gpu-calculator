# GPU算力计算工具 - 部署指南

## 目录

1. [快速开始](#快速开始)
2. [本地部署](#本地部署)
3. [Docker部署](#docker部署)
4. [生产环境部署](#生产环境部署)
5. [监控和日志](#监控和日志)
6. [故障排查](#故障排查)

---

## 快速开始

### 系统要求

- Python 3.10+
- Docker 20.10+ & Docker Compose 2.0+
- 至少2GB内存
- 至少5GB磁盘空间

### 快速安装

```bash
# 克隆仓库
git clone https://github.com/your-org/gpu-calculator.git
cd gpu-calculator

# 安装依赖
pip install -r requirements.txt

# 初始化数据库
cd src
python -c "from gpu_calculator.database import initialize_database; initialize_database()"

# 启动API服务
cd ..
cd src/gpu_calculator/api
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

---

## 本地部署

### 开发环境设置

#### 1. 虚拟环境

```bash
# 使用venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate  # Windows

# 使用conda
conda create -n gpu-calc python=3.10
conda activate gpu-calc
```

#### 2. 安装依赖

```bash
pip install -r requirements.txt
```

#### 3. 配置环境变量

创建 `.env` 文件：

```env
# API配置
API_HOST=0.0.0.0
API_PORT=8000
API_LOG_LEVEL=INFO

# 数据库配置
DATABASE_URL=sqlite:////data/gpus.db

# Streamlit配置
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Redis配置（可选）
REDIS_URL=redis://localhost:6379/0
```

#### 4. 启动服务

**API服务**：

```bash
cd src/gpu_calculator/api
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Web UI**：

```bash
cd src/gpu_calculator/web
streamlit run main.py --server.port=8501
```

**CLI工具**：

```bash
cd src/gpu_calculator/cli
python main.py --help
```

---

## Docker部署

### 1. 构建镜像

```bash
# 构建所有阶段
docker build -t gpu-calculator:latest .

# 构建特定阶段
docker build --target api -t gpu-calculator:api .
docker build --target web -t gpu-calculator:web .
docker build --target production -t gpu-calculator:prod .
```

### 2. 使用Docker Compose

#### 开发环境

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

#### 初始化数据库

```bash
# 使用初始化配置文件启动
docker-compose --profile init up db-init
```

#### 生产环境

```bash
# 启动生产环境（包含Nginx）
docker-compose --profile production up -d
```

#### 监控服务（可选）

```bash
# 启动Prometheus和Grafana
docker-compose --profile monitoring up -d
```

### 3. Docker Compose服务说明

| 服务 | 端口 | 说明 |
|------|------|------|
| api | 8000 | FastAPI服务 |
| web | 8501 | Streamlit Web UI |
| redis | 6379 | Redis缓存 |
| nginx | 80, 443 | Nginx反向代理（生产） |
| prometheus | 9090 | Prometheus监控（可选） |
| grafana | 3000 | Grafana仪表板（可选） |

---

## 生产环境部署

### 1. 使用Gunicorn + Nginx

#### 启动生产服务器

```bash
# 使用生产镜像
docker build --target production -t gpu-calculator:prod .
docker run -d --name gpu-calc-prod -p 8000:8000 gpu-calculator:prod
```

#### Nginx配置

创建 `nginx/nginx.conf`：

```nginx
events {
    worker_connections 1024;
}

http {
    upstream api {
        server api:8000;
    }

    upstream web {
        server web:8501;
    }

    # API服务器
    server {
        listen 80;
        server_name api.yourdomain.com;

        location / {
            proxy_pass http://api;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        }
    }

    # Web UI
    server {
        listen 80;
        server_name app.yourdomain.com;

        location / {
            proxy_pass http://web;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        }
    }
}
```

### 2. 使用Systemd服务

创建 `/etc/systemd/system/gpu-calculator.service`：

```ini
[Unit]
Description=GPU Calculator API Service
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/opt/gpu-calculator
Environment="PATH=/opt/gpu-calculator/venv/bin"
ExecStart=/opt/gpu-calculator/venv/bin/gunicorn gpu_calculator.api.main:app \
    --workers 4 \
    --worker-class sync \
    --bind 0.0.0.0:8000 \
    --timeout 120 \
    --access-logfile /var/log/gpu-calculator/access.log \
    --error-logfile /var/log/gpu-calculator/error.log \
    --log-level info
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable gpu-calculator
sudo systemctl start gpu-calculator
sudo systemctl status gpu-calculator
```

### 3. 使用Kubernetes（可选）

创建 `k8s/deployment.yaml`：

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: gpu-calculator-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: gpu-calculator-api
  template:
    metadata:
      labels:
        app: gpu-calculator-api
    spec:
      containers:
      - name: api
        image: gpu-calculator:prod
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            configMapKeyRef:
              name: gpu-calc-config
              key: database-url
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: gpu-calculator-api
spec:
  selector:
    app: gpu-calculator-api
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

部署：

```bash
kubectl apply -f k8s/deployment.yaml
kubectl get pods
kubectl get services
```

---

## 监控和日志

### 1. 应用日志

**Docker**：

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f api
docker-compose logs -f web
```

**Systemd**：

```bash
# 查看服务日志
sudo journalctl -u gpu-calculator -f

# 查看应用日志
sudo tail -f /var/log/gpu-calculator/error.log
```

### 2. Prometheus + Grafana

访问Grafana：
- URL: http://localhost:3000
- 默认用户名: admin
- 默认密码: admin

配置Prometheus数据源：
1. 登录Grafana
2. 添加数据源：Prometheus
3. URL: http://prometheus:9090

导入仪表板：
1. Dashboard → Import
2. 上传JSON配置文件

### 3. 健康检查

**API健康检查**：

```bash
curl http://localhost:8000/health
```

**Web UI健康检查**：

```bash
curl http://localhost:8501/_stcore/health
```

---

## 故障排查

### 1. 服务无法启动

**问题**：API服务启动失败

```bash
# 检查端口占用
lsof -i :8000

# 检查日志
docker-compose logs api
```

**解决方案**：
- 更改端口
- 检查配置文件
- 查看详细错误日志

### 2. 数据库连接失败

**问题**：无法连接数据库

```bash
# 检查数据库文件
ls -la data/gpus.db

# 检查权限
chmod 664 data/gpus.db
```

**解决方案**：
- 检查DATABASE_URL配置
- 确保数据库文件存在
- 检查文件权限

### 3. 内存不足

**问题**：OOM（Out of Memory）错误

```bash
# 检查Docker容器内存
docker stats

# 调整Gunicorn worker数量
--workers 2  # 减少worker数量
```

**解决方案**：
- 增加系统内存
- 减少worker数量
- 使用Redis缓存

### 4. 网络连接问题

**问题**：服务之间无法通信

```bash
# 检查Docker网络
docker network inspect gpu-calc-network

# 测试服务连接
docker exec -it gpu-calculator-api ping gpu-calculator-web
```

**解决方案**：
- 确保所有服务在同一网络
- 检查DNS解析
- 验证防火墙规则

### 5. SSL证书问题

**问题**：HTTPS访问失败

```bash
# 检查证书文件
ls -la nginx/ssl/

# 测试证书
openssl x509 -in nginx/ssl/cert.pem -text -noout
```

**解决方案**：
- 使用有效的SSL证书
- 配置正确的证书路径
- 更新Nginx配置

---

## 性能优化

### 1. 启用Redis缓存

修改 `.env`：

```env
REDIS_URL=redis://localhost:6379/0
CACHE_TTL=3600  # 缓存1小时
```

### 2. 优化数据库查询

```python
# 添加数据库索引
CREATE INDEX idx_gpus_vendor ON gpus(vendor);
CREATE INDEX idx_gpus_memory ON gpus(memory);
CREATE INDEX idx_gpus_performance ON gpus(performance);
```

### 3. 使用CDN加速

配置Nginx缓存：

```nginx
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=my_cache:10m max_size=1g inactive=60m;

location /api/v1/ {
    proxy_cache my_cache;
    proxy_cache_valid 200 10m;
    proxy_pass http://api;
}
```

---

## 安全最佳实践

1. **环境变量管理**：使用 `.env` 文件，不要硬编码敏感信息
2. **HTTPS加密**：生产环境必须使用HTTPS
3. **防火墙配置**：只开放必要的端口
4. **定期更新**：及时更新依赖包和安全补丁
5. **日志监控**：定期检查异常日志和访问日志
6. **备份策略**：定期备份数据库和配置文件

---

## 支持和反馈

如有问题，请：
- 提交GitHub Issue
- 查看文档和FAQ
- 联系技术支持

---

**文档版本**: v1.0
**最后更新**: 2025年1月19日
