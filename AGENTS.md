# GPU算力计算工具 - AI Agent指南 (AGENTS)

**文档版本**：v1.0  
**编制日期**：2025年1月18日  
**项目名称**：GPU算力计算工具 (GPU Calculator)  
**适用对象**：AI编码助手（如Cursor、Copilot、CodeLlama等）

---

## 1. 项目概览

### 1.1 项目目标
开发一个智能化的GPU算力计算工具，帮助用户：
- 快速检索和比较主流GPU卡配置参数（含国产GPU）
- 维护和查询模型关键配置参数（含国产模型）
- 评估GPU需求：根据训练任务判断GPU是否可支持
- 估算训练资源：预测需要多少张GPU、需要多少训练时间
- 优化成本效率：推荐最优的硬件配置方案
- 支持国产化：全面支持华为昇腾、沐曦、天数智芯等国产GPU

### 1.2 技术栈
- **后端**：Python 3.10+, FastAPI 0.104+, SQLAlchemy 2.0+
- **前端**：Streamlit 1.28+, Plotly, Pandas
- **数据库**：SQLite（Phase 1 MVP）
- **测试**：Pytest 7.4+, pytest-cov 4.1+

### 1.3 项目结构
```
gpu-calculator/
├── README.md                 # 项目文档
├── requirements.txt          # Python依赖
├── pyproject.toml         # Python项目配置
├── .gitignore              # Git忽略文件
├── src/                    # 源代码目录
│   ├── __init__.py
│   ├── algorithms/        # 核心算法模块
│   ├── gpu_calculator/     # GPU计算引擎
│   ├── models/             # 数据模型（GPU, 模型）
│   └── tests/              # 测试代码
└── docs/                   # 文档目录
    ├── 需求规格说明书_v1.0.md  # 需求规格（主锚点）
    └── AGENTS.md          # 本文件
```

---

## 2. 代码库结构

### 2.1 已有模块
| 模块 | 文件路径 | 状态 | LSP错误 |
|--------|----------|------|----------|
| GPU数据模型 | `src/models/gpu_model.py` | ⚠️ 有LSP错误 | 是 |
| GPU数据库管理 | `src/gpu_calculator/database.py` | ✅ 正常 | 否 |
| GPU计算初始化 | `src/gpu_calculator/__init__.py` | ✅ 正常 | 否 |
| 算法模块初始化 | `src/algorithms/__init__.py` | ✅ 正常 | 否 |
| 模型模块初始化 | `src/models/__init__.py` | ✅ 正常 | 否 |
| 测试模块初始化 | `tests/__init__.py` | ✅ 正常 | 否 |

### 2.2 待开发模块
| 模块 | 文件路径 | 优先级 | Phase |
|--------|----------|----------|------|
| 核心算法实现 | `src/algorithms/` | P0 | 1 |
| 模型数据库 | `src/models/` | P0 | 1 |
| FastAPI应用 | `src/gpu_calculator/api/` | P1 | 1 |
| Streamlit Web UI | `src/gpu_calculator/web/` | P1 | 1 |
| CLI工具 | `src/gpu_calculator/cli/` | P1 | 2 |
| 单元测试 | `src/gpu_calculator/` → `tests/` | P0 | 1 |

---

## 3. 代码风格指南

### 3.1 命名约定
- 使用**蛇形命名法**（snake_case）表示类名和变量名
- 使用**帕斯卡命名法**（PascalCase）表示常量
- 使用**大驼峰命名法**（CamelCase）表示类名

**示例：**
```python
# 类名
class GPUManager:
    pass

# 变量名和函数名
def calculate_flops(model_params):
    pass

# 常量名
MAX_GPUS = 8
DEFAULT_BATCH_SIZE = 128
```

### 3.2 导入顺序
```python
# 标准库导入
import json
import os
from typing import List, Dict, Optional, Any

# 第三方库导入（分组）
import numpy as np
import pandas as pd

# 本地模块导入
from .gpu_model import GPU, INITIAL_GPUS
from .database import GPUManager
```

### 3.3 类型注解
```python
# 使用PEP 484类型注解
from typing import Optional, List, Dict, Any, Callable, Union
from datetime import datetime

# 示例
def calculate_training_time(
    model_params: Dict[str, Any],
    gpu_specs: GPU,
    num_gpus: int
) -> float:
    """计算训练时间（小时）"""
    pass
```

### 3.4 错误处理
```python
# 使用自定义异常类
class GPUNotFoundError(Exception):
    """GPU未找到异常"""
    def __init__(self, gpu_id: str):
        self.gpu_id = gpu_id
        super().__init__(f"GPU未找到: {gpu_id}")

# 统一错误响应格式
error_response = {
    "success": False,
    "error": {
        "code": "GPU_NOT_FOUND",
        "message": f"GPU {gpu_id} 不存在",
        "details": {}
    }
}
```

### 3.5 日志记录
```python
import logging

# 配置日志
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# 使用结构化日志
logger.info(f"开始计算: model={model_id}, gpu={gpu_id}")
logger.warning(f"显存接近上限: {usage_pct}%")
```

### 3.6 文档字符串规范
```python
# 类和模块使用Docstring
class GPUCalculator:
    """GPU计算引擎
    
    提供FLOPs计算、显存估算、训练时间预测等功能。
    """
    
    def __init__(self):
        """初始化计算引擎"""
        pass
```

---

## 4. 构建和测试指南

### 4.1 开发环境搭建
```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 激活虚拟环境（推荐使用venv或conda）
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. 安装开发工具（可选）
pip install black pytest pytest-cov isort mypy
```

### 4.2 运行测试
```bash
# 运行所有测试
pytest tests/ -v --cov=src --cov-report=term

# 运行单个测试模块
pytest tests/unit/test_calculator.py -v

# 运行集成测试
pytest tests/integration/ -v

# 生成覆盖率报告
pytest --cov=src --cov-report=html
```

### 4.3 代码质量检查
```bash
# 代码格式化
black src/ --line-length 88 --check

# 类型检查
mypy src/ --strict --ignore-missing-imports

# 导入排序
isort src/ --profile black

# 一次性检查（使用pre-commit配置）
pre-commit run --all-files
```

### 4.4 构建命令
```bash
# 构建项目（用于打包）
python -m build

# 创建分发包（可选）
python setup.py sdist
python setup.py bdist_wheel
```

---

## 5. 待开发任务清单

### 5.1 Phase 1 - 核心功能（优先级P0）

#### 5.1.1 核心算法模块 `src/algorithms/`

| 任务ID | 任务名称 | 文件 | 优先级 | 预估时间 | 依赖 |
|--------|----------|------|----------|--------|
| A-001 | 创建algorithms目录结构 | `src/algorithms/__init__.py` | P0 | 0.5h | 无 |
| A-002 | 实现FLOPs计算算法 | `src/algorithms/flops_calculator.py` | P0 | 2h | ✅ GPU数据模型 |
| A-003 | 实现显存估算算法 | `src/algorithms/memory_calculator.py` | P0 | 2h | ✅ NumPy |
| A-004 | 实现训练时间估算算法 | `src/algorithms/training_time_calculator.py` | P0 | 2h | ✅ GPU数据模型 |
| A-005 | 实现⭐卡间带宽检查算法 | `src/algorithms/bandwidth_checker.py` | P0 | 3h | ✅ GPU数据模型 |
| A-006 | 实现⭐通信效率估算算法 | `src/algorithms/communication_efficiency.py` | P0 | 3h | ✅ GPU数据模型 |
| A-007 | 实现GPU推荐算法 | `src/algorithms/gpu_recommendation.py` | P0 | 2h | ✅ GPU数据模型、成本估算 |
| A-008 | 实现多机互联检查算法 | `src/algorithms/multi_node_checker.py` | P1 | 2h | ✅ GPU数据模型、网络评估 |
| A-009 | 添加单元测试 | `tests/unit/test_algorithms.py` | P0 | 1h | A-002至A-008 |

#### 5.1.2 模型数据库 `src/models/`

| 任务ID | 任务名称 | 文件 | 优先级 | 预估时间 | 依赖 |
|--------|----------|------|----------|--------|
| M-001 | 创建GPU数据模型（修复LSP错误） | `src/models/gpu_model.py` | P0 | 1h | ❌ 待修复LSP错误 |
| M-002 | 创建模型数据模型 | `src/models/model_model.py` | P0 | 1h | 无 |
| M-003 | 添加基础模型数据录入 | `src/models/base_models.py` | P1 | 1h | M-002 |
| M-004 | 创建HuggingFace模型数据源 | `src/models/huggingface_source.py` | P1 | 2h | requests库 |
| M-005 | 添加单元测试 | `tests/unit/test_models.py` | P0 | 1h | M-001至M-004 |

#### 5.1.3 FastAPI应用 `src/gpu_calculator/api/`

| 任务ID | 任务名称 | 文件 | 优先级 | 预估时间 | 依赖 |
|--------|----------|------|----------|--------|
| API-001 | 创建FastAPI应用骨架 | `src/gpu_calculator/api/main.py` | P1 | 1h | FastAPI、Pydantic |
| API-002 | 实现GPU相关端点 | `src/gpu_calculator/api/endpoints/gpu.py` | P1 | 2h | 数据库、GPU模型 |
| API-003 | 实现模型相关端点 | `src/gpu_calculator/api/endpoints/models.py` | P1 | 2h | 数据库、模型模型 |
| API-004 | 实现计算端点 | `src/gpu_calculator/api/endpoints/calculate.py` | P1 | 1h | 所有算法模块 |
| API-005 | 添加Pydantic模型 | `src/gpu_calculator/api/models/` | P1 | 2h | 数据验证 |
| API-006 | 添加单元测试 | `tests/unit/test_api.py` | P1 | 1h | API-001至API-005 |

#### 5.1.4 Streamlit Web UI `src/gpu_calculator/web/`

| 任务ID | 任务名称 | 文件 | 优先级 | 预估时间 | 依赖 |
|--------|----------|------|----------|--------|
| WEB-001 | 创建Streamlit应用骨架 | `src/gpu_calculator/web/main.py` | P1 | 1h | Streamlit |
| WEB-002 | 实现模型选择页面 | `src/gpu_calculator/web/pages/model_selector.py` | P1 | 2h | 数据库 |
| WEB-003 | 实现GPU选择页面 | `src/gpu_calculator/web/pages/gpu_selector.py` | P1 | 2h | 数据库 |
| WEB-004 | 实现训练配置表单 | `src/gpu_calculator/web/pages/training_config.py` | P1 | 2h | 算法模块 |
| WEB-005 | 实现结果展示面板 | `src/gpu_calculator/web/pages/results.py` | P1 | 1h | 算法、可视化 |
| WEB-006 | 实现GPU对比页面 | `src/gpu_calculator/web/pages/gpu_comparison.py` | P1 | 1h | 数据库、Plotly |
| WEB-007 | 添加数据可视化 | `src/gpu_calculator/web/components/charts.py` | P1 | 2h | Plotly、Pandas |
| WEB-008 | 实现配置保存/加载 | `src/gpu_calculator/web/utils/state_manager.py` | P1 | 2h | Streamlit状态管理 |

#### 5.1.5 CLI工具 `src/gpu_calculator/cli/`

| 任务ID | 任务名称 | 文件 | 优先级 | 预估时间 | 依赖 |
|--------|----------|------|----------|--------|
| CLI-001 | 创建CLI应用骨架 | `src/gpu_calculator/cli/main.py` | P1 | 1h | Click/Typer |
| CLI-002 | 实现命令行参数解析 | `src/gpu_calculator/cli/commands.py` | P1 | 2h | A-001 |
| CLI-003 | 实现单次计算模式 | `src/gpu_calculator/cli/single_calc.py` | P1 | 2h | 算法模块、数据库 |
| CLI-004 | 实现批量计算模式 | `src/gpu_calculator/cli/batch_calc.py` | P1 | 2h | A-001、A-003 |
| CLI-005 | 添加美化输出（Rich库） | `src/gpu_calculator/cli/formatters.py` | P1 | 2h | Rich库 |

---

## 6. 测试指南

### 6.1 单元测试规范

#### 6.1.1 测试覆盖率目标
- **Phase 1目标**：核心算法覆盖率 ≥ 80%
- **API端点覆盖率**：≥ 75%
- **总体代码覆盖率**：≥ 70%

#### 6.1.2 测试文件结构
```
tests/
├── __init__.py
├── unit/                   # 单元测试
│   ├── __init__.py
│   ├── test_algorithms.py    # 算法模块测试
│   ├── test_models.py       # 模型模块测试
│   └── test_api.py         # API端点测试
└── integration/              # 集成测试
    ├── __init__.py
    └── test_web_app.py    # Web应用集成测试
```

#### 6.1.3 测试用例示例

```python
# FLOPs计算测试
def test_calculate_flops_for_transformer():
    """测试Transformer模型FLOPs计算"""
    model = Model(
        parameters_billion=70,
        n_layers=80,
        hidden_size=8192
    )
    
    # 预期结果
    expected_flops = 6 * 70e9 * 200e9  # 6 × N × D
    assert expected_flops == 8.4e22
    
    # 实际计算
    result = calculate_flops_transformer(model)
    assert result == expected_flops

# 显存估算测试
def test_estimate_memory_for_llama70b():
    """测试LLaMA 2 70B显存估算"""
    model = Model(parameters_billion=70)
    
    # AdamW优化器，bf16精度
    expected_gb = 70 * 2 * 2  # 参数 + 梯度 + 优化器
    # 加上激活值（简化计算）
    activation_gb = 70 * 2 * 0.5
    total_gb = expected_gb + activation_gb
    
    result = estimate_memory(model, optimizer="adamw", precision="bf16")
    assert abs(result - total_gb) < 5.0  # 允许5%误差

# 卡间带宽检查测试
def test_bandwidth_check():
    """测试卡间带宽检查逻辑"""
    gpu_h200 = get_gpu("nvidia_h200_141g")  # 900 GB/s
    gpu_rtx5090 = get_gpu("nvidia_rtx5090_32g")  # 128 GB/s
    
    # 应该识别RTX 5090带宽不足
    result = check_bandwidth_feasibility(gpu_rtx5090, num_gpus=8)
    assert not result['feasible']
    assert 'PCIe带宽不足' in result['reason']

# 通信效率测试
def test_communication_efficiency():
    """测试通信效率估算"""
    # TP策略应该比DP有更高通信开销
    eff_dp = estimate_communication_efficiency("dp", num_gpus=8, bandwidth=900)
    eff_tp = estimate_communication_efficiency("tp", num_gpus=8, bandwidth=900)
    
    assert eff_tp < eff_dp  # TP通信开销更大
```

### 6.1.4 测试运行命令

```bash
# 运行所有单元测试
pytest tests/unit/ -v --cov=src --cov-report=term

# 运行测试并生成覆盖率HTML报告
pytest tests/unit/ -v --cov=src --cov-report=html --cov-report=term

# 查看覆盖率报告
open htmlcov/index.html

# 运行特定测试
pytest tests/unit/test_algorithms.py::test_calculate_flops -v

# 查看测试覆盖率
pytest --cov=src --cov-report=term-missing
```

---

## 7. 部署指南

### 7.1 本地开发环境
```bash
# 1. 启动应用（Web UI）
cd gpu-calculator
streamlit run src/gpu_calculator/web/main.py

# 2. 启动API服务
cd gpu-calculator
uvicorn src.gpu_calculator.api.main:app --reload --host 0.0.0.0 --port 8000

# 3. 初始化数据库
cd src
python -c "from gpu_calculator.database import initialize_database; initialize_database()"
```

### 7.2 生产环境部署

```bash
# 使用Gunicorn作为生产WSGI服务器
gunicorn src.gpu_calculator.api.main:app \
  --workers 4 \
  --worker-class sync \
  --bind 0.0.0.0:8000 \
  --access-logfile /var/log/gpu-calculator/access.log \
  --error-logfile /var/log/gpu-calculator/error.log \
  --log-level info

# 使用Nginx作为反向代理（配置示例）
upstream gpu_calculator {
    server 0.0.0.0:8000;
}

# 使用Systemd服务管理（可选）
# 创建 /etc/systemd/system/gpu-calculator.service
```

---

## 8. 故障排查指南

### 8.1 常见问题及解决方案

#### 8.1.1 数据库相关

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| 数据库锁定 | 其他进程正在使用数据库 | 检查并关闭其他进程，使用SQLite的WAL模式 |
| 数据库迁移错误 | SQLAlchemy模型与数据库不匹配 | 删除旧的数据库文件或使用`alembic upgrade head` |
| GPU数据未找到 | GPU ID错误或数据库为空 | 运行初始化脚本重新导入数据 |

#### 8.1.2 API相关

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| API响应慢 | 数据库查询慢、算法计算复杂 | 使用缓存（Redis）、优化数据库查询、添加索引 |
| 端口404错误 | GPU或模型不存在 | 检查数据库状态，返回正确的错误信息 |
| 端口500错误 | 服务器内部错误 | 检查日志，查看完整错误堆栈 |
| 计算结果不准确 | 算法实现错误 | 使用单元测试验证算法正确性 |

#### 8.1.3 UI相关

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| Streamlit应用无法启动 | 端口被占用或依赖冲突 | 检查8000端口，使用`--server.port 8501` |
| GPU选择列表为空 | 数据库初始化失败或查询失败 | 检查数据库连接和初始化日志 |
| 计算结果不显示 | JavaScript错误或数据加载失败 | 检查浏览器控制台错误，查看Streamlit日志 |
| GPU对比图表不显示 | Plotly或数据格式问题 | 验证数据格式，检查图表组件代码 |

---

## 9. 性能优化建议

### 9.1 数据库优化
```python
# 为GPU表添加索引
CREATE INDEX idx_gpus_vendor ON gpus(vendor_id);
CREATE INDEX idx_gpus_memory ON gpus(memory_gb);
CREATE INDEX idx_gpus_performance ON gpus(compute_performance);

# 为模型表添加索引
CREATE INDEX idx_models_family ON models(family);
CREATE INDEX idx_models_params ON models(parameters_billion);

# 使用查询优化
# 使用join而不是子查询
# 使用select只查询需要的字段
```

### 9.2 算法优化
```python
# 使用NumPy向量化计算
import numpy as np

# 优化前：避免逐项计算
def calculate_total_flops_vectorized(flops_per_sample, n_samples):
    # 向量化计算
    total_flops = np.sum(flops_per_sample) * n_samples
    return total_flops

# 使用缓存避免重复计算
from functools import lru_cache

@lru_cache(maxsize=128)
def get_gpu_specs(gpu_id):
    """缓存GPU规格查询"""
    return database.get_gpu_by_id(gpu_id)
```

### 9.3 API响应优化
```python
# 使用异步数据库查询
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

async def get_gpu_async(gpu_id: str):
    """异步获取GPU信息"""
    async with AsyncSession(engine) as session:
        result = await session.execute(
            select(GPU).where(GPU.gpu_id == gpu_id)
        )
        return result.scalar_one()
```

---

## 10. 代码审查清单

### 10.1 代码审查要点

#### 10.1.1 安全性检查
- [ ] SQL注入防护：使用参数化查询而非字符串拼接
- [ ] 输入验证：所有用户输入必须经过Pydantic模型验证
- [ ] 错误信息泄露：不在错误信息中暴露敏感数据（如数据库路径、API密钥）
- [ ] 认证和授权：Phase 1 MVP不实现用户认证功能

#### 10.1.2 代码质量检查
- [ ] 遵循PEP 8代码风格指南
- [ ] 所有函数和类都有Docstring文档
- [ ] 使用类型注解（Type Hints）
- [ ] 避免硬编码：将GPU ID等常量定义为配置项
- [ ] 异常处理：使用自定义异常类而非通用Exception

#### 10.1.3 性能检查
- [ ] 数据库查询优化：使用索引、避免N+1查询问题
- [ ] 算法复杂度：大模型计算应向量化或使用缓存
- [ ] API响应时间：所有端点应在2秒内响应
- [ ] 内存使用：监控大模型加载时的内存占用

#### 10.1.4 测试检查
- [ ] 核心算法单元测试覆盖率 ≥ 80%
- [ ] API端点测试覆盖率 ≥ 75%
- [ ] 集成测试覆盖主要用户流程

### 10.2 LSP错误修复
```python
# 修复src/models/gpu_model.py中的LSP错误
# 主要问题：
# 1. 使用field(default=...)而不是为嵌套字典创建单独类
# 2. 避免过度使用嵌套dataclass
# 3. 为复杂类型（如ComputePerformance）使用Dict类型而非dataclass

# 示例：将ComputePerformance改为dataclass
from dataclasses import dataclass

@dataclass
class ComputePerformance:
    fp64_tflops: Optional[float] = None
    fp32_tflops: Optional[Dict[str, float]] = None
    # ... 其他字段
```

---

## 11. AI Agent使用指南

### 11.1 给AI Agent的总体指导

#### 11.1.1 核心原则
1. **理解需求优先级**
   - P0任务（核心算法、数据库、基础API、Web UI）优先完成
   - P1任务（GPU推荐、CLI工具）次优先
   - P2任务（高级功能）暂不开始开发

2. **遵循代码风格**
   - 使用Python类型注解
   - 遵循PEP 8命名规范
   - 所有函数和类添加Docstring
   - 避免硬编码，使用配置文件

3. **优先实现功能**
   - 9款GPU数据录入（含LSP错误修复）
   - 核心算法模块（FLOPs、显存、训练时间）
   - 卡间带宽检查和通信效率估算 ⭐⭐
   - GPU数量推荐
   - FastAPI基础端点
   - Streamlit基础Web UI

4. **代码质量保证**
   - 每个模块编写单元测试
   - 目标核心算法覆盖率 ≥ 80%
   - 目标API端点覆盖率 ≥ 75%
   - 修复所有LSP错误和类型注解问题

5. **测试驱动开发**
   - TDD（测试驱动开发）：先写测试用例，再实现功能
   - 运行测试确保代码正确性
   - 使用模拟数据验证算法准确性

### 11.2 模块开发顺序

#### 11.2.1 核心算法模块（src/algorithms/）
1. **FLOPs计算** (`flops_calculator.py`)
   - 实现Transformer模型公式：`总FLOPs = 6 × N × D`
   - 实现通用模型公式：`总FLOPs = FLOPs_per_forward × (1 + backward_ratio) × n_epochs × n_samples`
   - 支持不同精度计算（FP32/FP16/BF16）
   - 单元测试：测试不同模型和精度的FLOPs计算

2. **显存估算** (`memory_calculator.py`)
   - 实现基础公式：`总显存 = 参数 + 梯度 + 优化器 + 激活值`
   - 支持AdamW/Adam优化器状态计算
   - 支持混合精度训练（FP32/FP16/BF16）
   - 考虑批次大小和序列长度对激活值的影响
   - 单元测试：验证不同模型、优化器、精度的显存计算

3. **训练时间估算** (`training_time_calculator.py`)
   - 实现基础公式：`时间 = 总FLOPs / (GPU数量 × GPU_FLOPS × 利用率)`
   - 支持不同并行策略（DP/TP/PP/EP）的时间估算
   - 使用经验利用率值（LLM 30-40%，CNN 40-50%）
   - 考虑通信开销的影响（⭐⭐关键功能）
   - 单元测试：验证不同GPU和并行策略的时间估算

4. **卡间带宽检查** (`bandwidth_checker.py`) ⭐⭐
   - 实现带宽等级判定（L1-L6）
   - 计算通信开销比例
   - 估算实际训练效率
   - 支持多机互联检查
   - 实现可行性判断逻辑（效率阈值<50%）
   - 单元测试：验证不同GPU的带宽检查逻辑

5. **通信效率估算** (`communication_efficiency.py`) ⭐⭐
   - 计算不同并行策略的通信数据量
   - DP: freq_multiplier = 1.0（每step同步一次）
   - TP: freq_multiplier = n_layers（每层同步）
   - PP: freq_multiplier = n_layers / num_gpus
   - 计算通信时间和开销比例
   - 单元测试：验证不同策略的通信效率计算

6. **GPU推荐** (`gpu_recommendation.py`)
   - 实现综合评分算法：`Fit Score = (归一化效率 × 0.6) + (归一化成本 × 0.4)`
   - 支持多GPU配置对比和推荐
   - 基于显存、带宽、成本的多维度推荐
   - 实现Top N配置推荐
   - 单元测试：验证推荐算法的准确性

7. **多机互联检查** (`multi_node_checker.py`)
   - 评估跨节点网络带宽需求
   - 支持InfiniBand vs 以太网评估
   - 计算跨节点通信开销比例
   - 判定网络是否成为瓶颈
   - 单元测试：验证不同网络配置的检查逻辑

#### 11.2.2 FastAPI应用（src/gpu_calculator/api/）
1. **应用初始化** (`main.py`)
   - FastAPI应用配置
   - CORS配置
   - 错误处理中间件
   - 日志配置

2. **GPU端点** (`endpoints/gpu.py`)
   - GET /api/v1/gpus - 列出所有GPU
   - GET /api/v1/gpus/{gpu_id} - 获取GPU详情
   - GET /api/v1/gpus/search - 搜索GPU
   - POST /api/v1/gpus/compare - 对比多个GPU

3. **模型端点** (`endpoints/models.py`)
   - GET /api/v1/models - 列出所有模型
   - GET /api/v1/models/{model_id} - 获取模型详情
   - GET /api/v1/models/search - 搜索模型

4. **计算端点** (`endpoints/calculate.py`)
   - POST /api/v1/calculate/flops - 计算FLOPs
   - POST /api/v1/calculate/memory - 估算显存需求
   - POST /api/v1/calculate/time - 估算训练时间
   - POST /api/v1/calculate/feasibility - 可行性分析
   - POST /api/v1/calculate/bandwidth-check - 带宽检查 ⭐
   - POST /api/v1/calculate/communication-efficiency - 通信效率估算 ⭐
   - POST /api/v1/recommend/gpu - GPU推荐

5. **Pydantic模型** (`models/`)
   - 请求/响应模型定义
   - GPU数据模型
   - 模型数据模型
   - 计算请求/响应模型

#### 11.2.3 Streamlit Web UI（src/gpu_calculator/web/）
1. **应用主入口** (`main.py`)
   - Streamlit应用配置
   - 页面路由和组件

2. **页面组件**
   - 模型选择页面 (`pages/model_selector.py`)
   - GPU选择页面 (`pages/gpu_selector.py`)
   - 训练配置表单 (`pages/training_config.py`)
   - 结果展示面板 (`pages/results.py`)
   - GPU对比页面 (`pages/gpu_comparison.py`)
   - 图表组件 (`components/charts.py`)

3. **工具类**
   - 状态管理 (`utils/state_manager.py`)
   - 数据加载工具
   - UI辅助函数

#### 11.2.4 CLI工具（src/gpu_calculator/cli/）
1. **应用主入口** (`main.py`)
   - Click命令行接口

2. **命令处理** (`commands/`)
   - 单次计算命令 (`single_calc.py`)
   - 批量计算命令 (`batch_calc.py`)
   - 表单格式化 (`formatters.py`)
   - 输出美化 (`formatters.py` - 使用Rich库）

#### 11.2.5 单元测试（tests/unit/）
1. **算法测试** (`test_algorithms.py`)
   - FLOPs计算测试
   - 显存估算测试
   - 训练时间估算测试
   - 带宽检查测试
   - 通信效率测试
   - GPU推荐测试

2. **API测试** (`test_api.py`)
   - GPU端点测试
   - 模型端点测试
   - 计算端点测试
   - Pydantic模型验证测试

3. **集成测试** (`tests/integration/`)
   - Web应用集成测试
   - API端到端点测试

---

## 12. 重要注意事项

### 12.1 开发优先级确认
**P0 - 必须完成（阻塞P1任务）：**
1. ✅ 修复`src/models/gpu_model.py`中的LSP错误
2. ✅ 完成核心算法模块（src/algorithms/）
3. ✅ 完成FastAPI基础端点
4. ✅ 完成Streamlit基础Web UI
5. ✅ 添加数据验证（Pydantic）
6. ✅ 编写单元测试（核心算法模块）
7. ✅ 实现GPU CRUD操作
8. ✅ 实现基础模型数据库（9款GPU）

**P1 - 尽量完成（不阻塞P0）：**
1. CLI工具基础框架
2. 数据可视化（Plotly图表）
3. GPU推荐算法
4. 多机互联检查算法
5. 模型数据库扩展（支持自定义模型）
6. 集成测试框架搭建

**P2 - 暂不开始：**
1. 实时GPU价格API集成
2. Hugging Face/Mo搭社区API集成
3. 用户账户和配置保存
4. 性能优化和高级缓存
5. 完整API文档（Swagger）

### 12.2 数据完整性保证
1. **数据来源追踪**
   - 所有GPU和模型数据必须标注来源和可靠性等级
   - Phase 1的9款GPU数据必须完整

2. **算法准确性**
   - 核心算法必须通过单元测试验证
   - FLOPs计算误差 < 5%
   - 显存估算误差 < 10%
   - 时间估算误差 < 20%

3. **兼容性**
   - Web UI在Chrome、Firefox、Edge最新版正常显示
   - Python 3.10+兼容性
   - Streamlit 1.28+版本

### 12.3 性能基准
- 单GPU FLOPs查询响应时间 < 100ms
- GPU列表查询响应时间 < 200ms
- 复杂计算（可行性分析）响应时间 < 2s
- API整体响应时间 < 2s（平均值）

---

## 13. 版本历史

| 版本 | 日期 | 主要变更 | 编制人 |
|------|------|----------|--------|
| v1.0 | 2025-01-18 | 初始版本，创建AGENTS.md指南 | AI助手 |

---

## 附录：快速参考

### A. 关键技术点
1. **卡间带宽是关键**：NVLink 5.0 (900 GB/s) vs PCIe 5.0 (128 GB/s) = 7倍差距
2. **通信效率影响**：带宽差异会直接导致2-3倍的训练时间差异
3. **并行策略**：TP对带宽最敏感，次之是PP，DP相对较低
4. **国产GPU支持**：沐曦C500的MetaXLink优秀，天数智芯仅PCIe受限

### B. 核心公式
```
# Transformer模型FLOPs
总FLOPs = 6 × N × D

# 显存估算（AdamW优化器，bf16）
模型参数 = N × 2
优化器状态 = N × 8  # AdamW: 2倍
激活值 ≈ N × 0.5  # 简化估算
总显存 ≈ N × 2 + N × 8 + N × 0.5 = N × 10.5（倍）

# 训练时间（含通信开销）
时间 = 总FLOPs / (GPU数量 × GPU_FLOPS × 利用率)
实际效率 = 1 / (1 + 通信开销比例)
```

### C. Phase 1完成的9款GPU清单
1. NVIDIA A100 80GB (FP16: 624 TFLOPS, NVLink 3.0 300GB/s)
2. NVIDIA H100 80GB (FP16: 1980 TFLOPS, NVLink 4.0 600GB/s)
3. NVIDIA H200 141GB (FP16: 1980 TFLOPS, NVLink 5.0 900GB/s)
4. NVIDIA RTX 4090 24GB (FP16: 82.6 TFLOPS, PCIe 4.0 64GB/s)
5. NVIDIA RTX 5090 32GB (FP16: 165 TFLOPS, PCIe 5.0 128 GB/s)
6. 华为昇腾910B3 (FP16: 313 TFLOPS, HCCS 400GB/s)
7. 沐曦曦云C500 (FP16: 280 TFLOPS, MetaXLink ~700GB/s)
8. 天数智芯天垓150 (FP16: 147 TFLOPS, PCIe 4.0 64GB/s)
9. 天数智芯智铠100 (FP16: 96 TFLOPS, 推理专用)

---

**文档结束**

**下次更新建议**：
- Phase 1完成后，创建`v1.1`版本，添加已实现功能的详细说明
- Phase 1测试通过后，创建测试报告文档
- 收集用户反馈，更新AGENTS.md中的开发建议

**联系方式**：
如有问题或建议，请提交Issue到项目仓库或直接联系项目组。