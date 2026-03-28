# GPU算力计算工具 - Phase 2 & Phase 3

智能计算GPU训练需求和性能对比的全面解决方案。

**当前版本**: v2.0 (Phase 2 + Phase 3)

## 核心功能

- 🎮 **GPU数据库**: 支持9款GPU（5款NVIDIA + 4款国产）
- 🤖 **模型数据库**: 支持8款基础模型（LLaMA/GPT/通义千问/ChatGLM）
- ⚡ **核心算法**: FLOPs、显存、训练时间、带宽检查⭐、通信效率估算⭐
- 🌐 **Web界面**: Streamlit Web UI（5个页面）
- 💻 **CLI工具**: 完整命令行工具（单次计算、批量计算）
- 🔄 **RESTful API**: FastAPI后端（核心端点）
- 💰 **GPU价格**: 多云服务商价格对比和成本估算
- 🔍 **Hugging Face**: 模型搜索和参数自动提取
- 🐳 **Docker支持**: 多阶段构建和Docker Compose编排
- 📚 **完整文档**: 使用指南和部署文档

## 快速开始

### Docker部署（推荐）

```bash
# 克隆仓库
git clone https://github.com/your-org/gpu-calculator.git
cd gpu-calculator

# 使用Docker Compose启动所有服务
docker-compose up -d

# 访问服务
# API: http://localhost:8000
# Web UI: http://localhost:8501
# API文档: http://localhost:8000/docs
```

### 本地开发

```bash
# 安装依赖
pip install -r requirements.txt

# 初始化数据库
cd src
python -c "from gpu_calculator.database import initialize_database; initialize_database()"

# 启动API服务
cd gpu_calculator/api
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 启动Web UI
cd ../web
streamlit run main.py

# 使用CLI工具
cd ../cli
python main.py --help
```

## 开发目标（已完成）

- ✅ 支持9款GPU（5款NVIDIA + 4款国产）
- ✅ 实现核心算法（FLOPs、显存、时间、带宽检查⭐）
- ✅ 提供Web界面（Streamlit）和CLI工具
- ✅ 实现RESTful API核心端点
- ✅ GPU价格集成和成本估算
- ✅ Hugging Face模型搜索
- ✅ Docker部署支持
- ✅ 完整部署文档

## Phase 1 MVP功能范围

### 已实现
- [ ] 项目初始化
- [ ] 需求规格说明书文档（`需求规格说明书_v1.0.md`）

### 待开发

#### 1. 项目基础架构
- [ ] 创建项目目录结构
- [ ] 配置Python虚拟环境
- [ ] 安装核心依赖
- [ ] 初始化Git仓库
- [ ] 创建基础配置文件

#### 2. GPU数据库模块
- [ ] 设计GPU数据模型
- [ ] 实现GPU数据库表（gpus, gpu_data_sources）
- [ ] 录入9款GPU数据：
  - [ ] NVIDIA A100 80GB
  - [ ] NVIDIA H100 80GB
  - [ ] NVIDIA H200 141GB
  - [ ] NVIDIA RTX 4090 24GB
  - [ ] NVIDIA RTX 5090 32GB
  - [ ] 华为昇腾910B3
  - [ ] 沐曦曦云C500
  - [ ] 天数智芯天垓150
  - [ ] 天数智芯智铠100
- [ ] 实现GPU CRUD API端点
- [ ] 实现GPU数据来源追踪功能

#### 3. 模型数据库模块
- [ ] 设计模型数据模型
- [ ] 实现模型数据库表（models, model_data_sources, model_hub_ids）
- [ ] 录入基础模型数据：
  - [ ] LLaMA 2系列（7B/13B/70B）
  - [ ] GPT系列
  - [ ] 通义千问（Qwen）系列
  - [ ] ChatGLM系列
- [ ] 集成Hugging Face API（可选）
- [ ] 集成魔搭社区API（可选）

#### 4. 核心算法实现 ⭐⭐⭐
- [ ] FLOPs计算算法：
  - [ ] Transformer模型公式：总FLOPs = 6 × N × D
  - [ ] 通用模型公式：总FLOPs = FLOPs_per_forward × (1 + backward_ratio) × n_epochs × n_samples
- [ ] 显存估算算法：
  - [ ] 基础公式：总显存 = 参数 + 梯度 + 优化器 + 激活值
  - [ ] ZeRO/FSDP优化显存计算
- [ ] 训练时间估算算法：
  - [ ] 基础公式：时间 = 总FLOPs / (GPU数量 × GPU_FLOPS × 利用率)
  - [ ] 利用率经验值（LLM 30-40%，CNN 40-50%）
- [ ] 卡间带宽检查算法 ⭐⭐⭐：
  - [ ] 通信开销计算（DP/TP/PP策略）
  - [ ] 带宽等级判定（L1-L6）
  - [ ] 通信效率估算
  - [ ] 可行性判定（效率阈值<50%）
- [ ] 多机互联检查算法：
  - [ ] 跨节点网络带宽评估
  - [ ] 网络类型影响分析（InfiniBand vs 以太网）
- [ ] GPU推荐算法：
  - [ ] 综合评分计算（效率60% + 成本40%）
  - [ ] 多GPU配置对比
  - [ ] Top 3配置推荐

#### 5. RESTful API实现
- [ ] 创建FastAPI应用骨架
- [ ] 实现GPU相关端点：
  - [ ] GET /api/v1/gpus
  - [ ] GET /api/v1/gpus/{gpu_id}
  - [ ] GET /api/v1/gpus/search
  - [ ] POST /api/v1/gpus/compare
- [ ] 实现模型相关端点：
  - [ ] GET /api/v1/models
  - [ ] GET /api/v1/models/{model_id}
  - [ ] GET /api/v1/models/search
- [ ] 实现计算端点：
  - [ ] POST /api/v1/calculate/memory
  - [ ] POST /api/v1/calculate/flops
  - [ ] POST /api/v1/calculate/time
  - [ ] POST /api/v1/calculate/feasibility ⭐
  - [ ] POST /api/v1/calculate/overhead ⭐
  - [ ] POST /api/v1/calculate/optimal
  - [ ] POST /api/v1/calculate/cost
- [ ] 实现数据验证（Pydantic模型）
- [ ] 添加API文档（Swagger/OpenAPI）

#### 6. Web UI实现（Streamlit MVP）
- [ ] 创建Streamlit应用骨架
- [ ] 实现模型选择页面
- [ ] 实现GPU选择页面
- [ ] 实现训练配置表单
- [ ] 实现结果展示面板
- [ ] 实现GPU对比功能
- [ ] 实现实时反馈功能
- [ ] 添加数据可视化图表
- [ ] 实现配置保存/加载

#### 7. CLI工具实现
- [ ] 创建CLI应用骨架（Click/Typer）
- [ ] 实现命令行参数解析
- [ ] 实现单次计算模式
- [ ] 实现批量计算模式
- [ ] 添加进度条显示
- [ ] 实现JSON格式输出
- [ ] 添加美化输出（Rich库）

#### 8. 测试
- [ ] 单元测试（核心算法）
- [ ] API端点测试
- [ ] 集成测试
- [ ] 性能测试

#### 9. 文档
- [ ] API使用文档
- [ ] CLI使用指南
- [ ] 部署指南
- [ ] 开发者文档

## 技术栈

### 后端
- Python 3.10+
- FastAPI 0.104+
- SQLAlchemy 2.0+
- Pydantic 2.5+

### 前端（Streamlit）
- Streamlit 1.28+
- Pandas
- Plotly

### 核心库
- NumPy（数值计算）
- Pandas（数据处理）
- SQLAlchemy（数据库ORM）

## 开发优先级

### P0 - 核心功能（必须完成）
1. GPU数据库和9款GPU数据录入
2. 模型数据库和基础模型数据录入
3. FLOPs计算算法
4. 显存估算算法
5. ⭐ 卡间带宽检查算法
6. ⭐ 通信效率估算算法
7. 基础训练时间估算
8. RESTful API核心端点
9. Streamlit Web UI基础功能

### P1 - 重要功能（尽量完成）
1. GPU推荐算法
2. GPU对比功能
3. 多机互联检查算法
4. 成本估算功能
5. 数据可视化图表
6. CLI工具基础功能

### P2 - 增强功能（可选）
1. 实时GPU价格API集成
2. Hugging Face API集成
3. 魔搭API集成
4. 完整API文档
5. 配置保存/加载功能

## 成功标准

### Phase 1 MVP完成标准
- ✅ 支持9款GPU查询和对比
- ✅ 支持基础模型查询（LLaMA/GPT/通义千问/ChatGLM）
- ✅ 能够计算FLOPs
- ✅ 能够估算显存需求
- ✅ 能够检查显存可行性
- ✅ ⭐ 能够检查卡间带宽可行性
- ✅ ⭐ 能够估算通信效率和实际训练时间
- ✅ 能够推荐GPU数量
- ✅ 能够估算基础训练时间
- ✅ 提供Web界面可用
- ✅ 提供CLI工具可用
- ✅ 提供RESTful API可用
- API响应时间 < 2秒
- 计算误差 < 20%

## 注意事项

1. **卡间带宽是关键**：必须优先实现带宽检查和通信效率估算算法
2. **数据来源追踪**：所有GPU和模型数据必须标注来源和可靠性等级
3. **国产GPU支持**：9款GPU中包含4款国产（昇腾910B3、沐曦C500、天垓150、智铠100）
4. **验证驱动**：每完成一个核心算法模块，立即进行单元测试验证

---

**开发开始日期**：2025年1月18日
**计划完成时间**：6周后（2025年3月）

---

## 使用指南

### 1. 快速开始

#### 安装依赖
```bash
pip install -r requirements.txt
```

#### 初始化数据库
```bash
cd src
python -c "from gpu_calculator.database import initialize_database; initialize_database()"
```

### 2. Streamlit Web UI

#### 启动Web界面
```bash
cd src/gpu_calculator/web
streamlit run main.py
```

浏览器将自动打开 `http://localhost:8501`

#### 功能说明

**快速计算**
- 选择模型和GPU
- 配置训练参数（Token数量、批次大小、训练轮数等）
- 查看计算结果（FLOPs、显存、训练时间、带宽可行性）

**模型对比**
- 选择多个模型进行对比
- 查看模型规格和性能差异

**GPU对比**
- 选择多个GPU进行对比
- 查看性能指标和成本估算

**性能分析**
- 查看性能排行榜
- 分析性能密度和功耗效率
- 查看成本效益分析

**配置管理器**
- 保存当前训练配置
- 加载已保存的配置
- 导出/导入配置文件

### 3. CLI 工具

#### 列出所有命令
```bash
cd src/gpu_calculator/cli
python main.py --help
```

#### 列出支持的GPU
```bash
python main.py gpu-list
```

#### 列出支持的模型
```bash
python main.py model-list
```

#### 快速计算
```bash
# 交互式模式
python main.py calculate quick --interactive

# 命令行参数模式
python main.py calculate quick \
  --model llama2_70b \
  --gpu nvidia_a100_80g \
  --tokens 2000000000000 \
  --batch-size 1 \
  --epochs 1 \
  --optimizer adamw \
  --precision bf16 \
  --strategy dp \
  --gpus 1
```

#### 单独计算功能
```bash
# 计算FLOPs
python main.py calculate flops \
  --model llama2_70b \
  --tokens 2000000000000 \
  --precision bf16

# 估算显存
python main.py calculate memory \
  --model llama2_70b \
  --gpu nvidia_a100_80g \
  --batch-size 1 \
  --optimizer adamw \
  --precision bf16

# 估算训练时间
python main.py calculate time \
  --model llama2_70b \
  --gpu nvidia_a100_80g \
  --tokens 2000000000000 \
  --batch-size 1 \
  --epochs 1 \
  --optimizer adamw \
  --precision bf16 \
  --strategy dp \
  --gpus 1
```

#### 批量计算

**从配置文件批量计算**
```bash
# 创建配置文件 batch_config.json
cat > batch_config.json << EOF
{
  "tasks": [
    {
      "name": "LLaMA 7B on A100",
      "model": "llama2_7b",
      "gpu": "nvidia_a100_80g",
      "tokens": 2000000000000,
      "batch_size": 1,
      "epochs": 1,
      "optimizer": "adamw",
      "precision": "bf16",
      "strategy": "dp",
      "num_gpus": 1
    },
    {
      "name": "LLaMA 70B on H100",
      "model": "llama2_70b",
      "gpu": "nvidia_h100_80g",
      "tokens": 2000000000000,
      "batch_size": 1,
      "epochs": 1,
      "optimizer": "adamw",
      "precision": "bf16",
      "strategy": "dp",
      "num_gpus": 1
    }
  ]
}
EOF

# 执行批量计算
python main.py batch from-file batch_config.json --output results.json
```

**对比多个GPU**
```bash
python main.py batch compare-gpus \
  llama2_70b \
  "nvidia_a100_80g,nvidia_h100_80g,nvidia_h200_141g" \
  --tokens 2000000000000 \
  --batch-size 1
```

**对比两个配置**
```bash
python main.py batch compare-configs config1.json config2.json
```

#### 查看已保存的配置
```bash
python main.py config-list
```

### 4. RESTful API

#### 启动API服务
```bash
cd src/gpu_calculator/api
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API文档将在 `http://localhost:8000/docs` 可用

#### API端点

**GPU相关**
```bash
# 列出所有GPU
curl http://localhost:8000/api/v1/gpus

# 获取GPU详情
curl http://localhost:8000/api/v1/gpus/nvidia_a100_80g

# 搜索GPU
curl "http://localhost:8000/api/v1/gpus/search?vendor=nvidia"

# 对比GPU
curl -X POST http://localhost:8000/api/v1/gpus/compare \
  -H "Content-Type: application/json" \
  -d '{"gpu_ids": ["nvidia_a100_80g", "nvidia_h100_80g"]}'
```

**模型相关**
```bash
# 列出所有模型
curl http://localhost:8000/api/v1/models

# 获取模型详情
curl http://localhost:8000/api/v1/models/llama2_70b

# 搜索模型
curl "http://localhost:8000/api/v1/models/search?family=llama"
```

**计算相关**
```bash
# 计算FLOPs
curl -X POST http://localhost:8000/api/v1/calculate/flops \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": "llama2_70b",
    "parameters_billion": 70,
    "num_tokens": 2000000000000,
    "precision": "bf16"
  }'

# 估算显存
curl -X POST http://localhost:8000/api/v1/calculate/memory \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": "llama2_70b",
    "parameters_billion": 70,
    "gpu_id": "nvidia_a100_80g",
    "batch_size": 1,
    "optimizer": "adamw",
    "precision": "bf16"
  }'

# 估算训练时间
curl -X POST http://localhost:8000/api/v1/calculate/time \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": "llama2_70b",
    "gpu_id": "nvidia_a100_80g",
    "num_tokens": 2000000000000,
    "batch_size": 1,
    "num_epochs": 1,
    "precision": "bf16",
    "parallel_strategy": "dp",
    "num_gpus": 1
  }'

# 可行性分析
curl -X POST http://localhost:8000/api/v1/calculate/feasibility \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": "llama2_70b",
    "gpu_id": "nvidia_a100_80g",
    "num_tokens": 2000000000000,
    "batch_size": 1,
    "num_epochs": 1,
    "precision": "bf16",
    "parallel_strategy": "dp",
    "num_gpus": 1
  }'
```

### 5. 支持的GPU和模型

#### GPU列表
- NVIDIA A100 80GB (FP16: 624 TFLOPS, NVLink 3.0 300GB/s)
- NVIDIA H100 80GB (FP16: 1980 TFLOPS, NVLink 4.0 600GB/s)
- NVIDIA H200 141GB (FP16: 1980 TFLOPS, NVLink 5.0 900GB/s)
- NVIDIA RTX 4090 24GB (FP16: 82.6 TFLOPS, PCIe 4.0 64GB/s)
- NVIDIA RTX 5090 32GB (FP16: 165 TFLOPS, PCIe 5.0 128 GB/s)
- 华为昇腾910B3 (FP16: 313 TFLOPS, HCCS 400GB/s)
- 沐曦曦云C500 (FP16: 280 TFLOPS, MetaXLink ~700GB/s)
- 天数智芯天垓150 (FP16: 147 TFLOPS, PCIe 4.0 64GB/s)
- 天数智芯智铠100 (FP16: 96 TFLOPS, 推理专用)

#### 模型列表
- LLaMA 2 7B / 13B / 70B
- GPT-3 175B
- 通义千问7B / 14B / 72B
- ChatGLM-6B / 12B

### 6. 故障排查

#### 数据库初始化失败
```bash
# 删除旧数据库并重新初始化
rm gpus.db gpus.db-journal
cd src
python -c "from gpu_calculator.database import initialize_database; initialize_database()"
```

#### Streamlit应用无法启动
```bash
# 检查端口是否被占用
# 尝试使用其他端口
streamlit run main.py --server.port 8502
```

#### CLI工具编码问题（Windows）
```bash
# 设置UTF-8编码
set PYTHONIOENCODING=utf-8
python main.py --help
```

### 7. 开发者指南

#### 运行测试
```bash
# 运行所有测试
pytest tests/ -v

# 运行特定模块测试
pytest tests/unit/test_flops_calculator.py -v

# 生成覆盖率报告
pytest --cov=src --cov-report=html
```

#### 代码质量检查
```bash
# 代码格式化
black src/ --line-length 88

# 类型检查
mypy src/ --strict --ignore-missing-imports

# 导入排序
isort src/ --profile black
```

#### 项目结构
```
gpu-calculator/
├── src/
│   ├── algorithms/           # 核心算法模块
│   ├── gpu_calculator/        # GPU计算引擎
│   ├── models/               # 数据模型（GPU, 模型）
│   └── tests/                # 测试代码
└── docs/                     # 文档目录
```

## 版本历史

### v2.0 (Phase 2 + Phase 3)
- ✅ 所有Phase 1功能
- ✅ Streamlit Web UI（5个页面）
  - 快速计算器
  - 模型对比
  - GPU对比（含成本分析）
  - 性能分析
  - 配置管理器
- ✅ CLI工具（完整功能）
  - 单次计算模式
  - 批量计算模式
  - GPU/模型列表
  - Rich美化输出
- ✅ GPU价格集成
  - 支持多个云服务商（AWS、GCP、Azure）
  - 实时价格数据
  - 成本估算和对比
- ✅ Hugging Face集成
  - 模型搜索功能
  - 模型参数自动提取
  - 预定义热门模型
- ✅ Docker支持
  - 多阶段构建
  - Docker Compose编排
  - 生产环境配置
- ✅ 部署文档
  - 完整部署指南
  - 故障排查手册
  - 性能优化建议

### v1.0 (Phase 1 MVP)
- ✅ 支持9款GPU查询和对比
- ✅ 支持8款基础模型
- ✅ 核心算法实现（FLOPs、显存、训练时间、带宽检查）
- ✅ Streamlit Web UI（5个主要页面）
- ✅ CLI工具（单次计算、批量计算）
- ✅ RESTful API（核心端点）
- ✅ 配置管理功能
