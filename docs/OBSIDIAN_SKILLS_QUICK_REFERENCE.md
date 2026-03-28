# Obsidian-Skills 快速参考卡

**版本**: v1.0  
**更新时间**: 2026年1月27日

---

## 快速安装

```bash
# 克隆仓库
git clone https://github.com/kepano/obsidian-skills.git

# 复制技能到Claude Code
cp -r obsidian-skills/skills/* .claude/
```

---

## 验证安装

**Claude Code**:
```
/skills list
```

**Cursor**:
- 打开AI Assistant
- 查看已安装的技能

---

## 常用技能命令

### Obsidian Markdown
```
/skills obsidian-markdown:help                    # 查看帮助
/skills obsidian-markdown:format               # 格式化Markdown
```

### File Operations
```
/skills file-operations:list-files src/       # 列出文件
/skills file-operations:create-directory src/    # 创建目录
/skills file-operations:rename-files src/ *.py *_old.py  # 重命名文件
```

### Code Search
```
/skills code-search:find "import requests" src/        # 搜索导入
/skills code-search:find "def calculate" src/     # 搜索函数
```

### Code Generation
```
/skills code-generation:generate-function       # 生成函数
/skills code-generation:generate-test          # 生成测试
```

### Code Analysis
```
/skills code-analysis:analyze-structure src/    # 分析结构
/skills code-analysis:analyze-dependencies src/  # 分析依赖
```

---

## GPU Calculator项目中的应用

### 1. 文档编写

**场景**: 编写算法文档，包含数学公式

**输入示例**:
```
为memory_calculator.py编写技术文档
包含：
1. 算法原理
2. 数学公式（LaTeX格式）
3. 代码示例
4. 性能分析
```

**输出格式**:
```markdown
# Memory Calculator Algorithm

## 算法原理

显存计算基于以下公式：

$$
M_{total} = M_{params} + M_{gradients} + M_{optimizer} + M_{activations}
$$

## 代码示例

```python
def calculate_memory(parameters_billion, batch_size, optimizer):
    # 计算参数内存
    param_memory = parameters_billion * 2  # FP16
    ...
```

## 性能分析

| GPU | 批次大小 | 显存使用 | 效率 |
|------|---------|----------|------|
| A100 | 1 | 140GB | 95% |
```

## 架构图

```mermaid
graph TD
    Input -->[数据]
    Data --> [计算]
    Calculation --> [输出]
```
```

### 2. 代码分析

**场景**: 分析算法模块，提供优化建议

**输入示例**:
```
分析 src/algorithms/bandwidth_checker.py
评估：
1. 代码质量
2. 性能瓶颈
3. 优化机会
4. 重构建议
```

**输出**:
```
分析结果：

代码质量：B+ (85分)
- ✅ 结构清晰
- ✅ 类型注解完整
- ⚠️ 部分函数过长

性能瓶颈：
- 1. 数据库查询（占总时间60%）
- 2. 嵌套循环（占总时间25%）

优化建议：
- 1. 添加数据库索引
- 2. 使用缓存减少查询
- 3. 重构嵌套循环为列表推导式
```

### 3. 代码生成

**场景**: 生成新算法模块的代码框架

**输入示例**:
```
生成通信开销估算模块
功能：
1. 计算DP策略的通信开销
2. 计算TP策略的通信开销
3. 计算PP策略的通信开销

参数：
- model_parameters_billion: float
- total_flops: float
- num_gpus: int
- strategy: str (dp/tp/pp)
- bandwidth_gbps: float

返回：通信开销比例
```

**输出**:
```python
def calculate_communication_overhead(
    model_parameters_billion: float,
    total_flops: float,
    num_gpus: int,
    strategy: str,
    bandwidth_gbps: float,
) -> float:
    """
    计算通信开销比例

    Args:
        model_parameters_billion: 模型参数量（单位：十亿）
        total_flops: 总FLOPs
        num_gpus: GPU数量
        strategy: 并行策略
        bandwidth_gbps: 互联带宽（GB/s）

    Returns:
        通信开销比例（0-1）
    """
    # 实现代码...
```

### 4. 测试生成

**场景**: 为算法模块生成单元测试

**输入示例**:
```
为memory_calculator.py生成单元测试
覆盖：
1. 基本显存计算
2. 不同优化器（AdamW, Adam, SGD）
3. 不同精度（FP16, BF16, FP32）
4. 边界条件测试

测试覆盖率目标：>= 80%
```

**输出**:
```python
def test_calculate_memory_with_adamw():
    """测试AdamW优化器的显存计算"""
    # 测试代码...
```

---

## LaTeX数学公式

### 常用公式

**FLOPs计算**:
```latex
FLOPs_{total} = 6 \times N \times D
```

**显存计算**:
```latex
M_{total} = M_{params} + M_{gradients} + M_{optimizer} + M_{activations}
```

**训练时间**:
```latex
T = \frac{FLOPs_{total}}{GPU \times TFLOPS \times U \times (1 - r_{comm})}
```

**通信开销**:
```latex
r_{comm} = \frac{Comm\_Data \times freq\_multiplier}{Bandwidth \times Comm\_Time}
```

### 快速插入

**在文档中插入公式**:
```
FLOPs计算公式：$FLOPs = 6 \times N \times D$
```

**复杂公式**:
```
训练时间：
$$
T = \frac{FLOPs_{total}}{GPU \times TFLOPS \times U \times (1 - \frac{Comm\_Data \times freq\_multiplier}{Bandwidth \times Comm\_Time})
$$
```

---

## Mermaid图表

### 架构图
```mermaid
graph TD
    A[用户] --> B[Web UI]
    B --> C[API]
    C --> D[算法]
    D --> E[数据库]
    E --> F[GPU数据]
    E --> G[模型数据]
```

### 流程图
```mermaid
graph LR
    Start --> Input
    Input --> Calculate
    Calculate --> Result
    Result --> End
```

### 序列图
```mermaid
sequenceDiagram
    User->>System: 请求计算
    System->>Database: 查询数据
    Database->>Algorithm: 执行算法
    Algorithm->>User: 返回结果
```

---

## 文件操作

### 查看项目结构
```
/skills file-operations:list-tree src/
```

### 查看文件内容
```
/skills file-operations:read-file src/gpu_calculator/api/main.py
```

### 重命名文件
```
/skills file-operations:rename-files src/ old_*.py new_*.py
```

### 删除临时文件
```
/skills file-operations:delete-files src/temp/
```

---

## 开发工作流

### 1. 分析现有代码

**命令**:
```
/skills code-analysis:analyze-structure src/algorithms/
/skills code-analysis:analyze-dependencies src/
```

**输出**:
- 代码结构分析
- 依赖关系图
- 复杂度评估
- 重构建议

### 2. 生成新代码

**命令**:
```
/skills code-generation:generate-function
/skills code-generation:generate-test
```

**流程**:
1. 分析需求
2. 生成代码框架
3. 添加文档注释
4. 生成测试用例

### 3. 代码审查

**命令**:
```
/skills file-operations:read-file src/algorithms/memory_calculator.py
/skills code-search:find "def calculate" src/algorithms/memory_calculator.py
```

**关注点**:
- 代码质量
- 性能瓶颈
- 测试覆盖
- 文档完整性

---

## 实用技巧

### 1. 批量操作

**同时分析多个模块**:
```
/skills code-analysis:analyze-structure src/algorithms/
/skills code-analysis:analyze-structure src/models/
/skills code-analysis:analyze-structure src/gpu_calculator/
```

### 2. 搜索和组合

**搜索所有导入**:
```
/skills code-search:find "import" src/
```

**搜索特定函数**:
```
/skills code-search:find "def calculate_" src/algorithms/
```

### 3. 快速验证

**语法检查**:
```
/skills obsidian-markdown:format docs/README.md
```

**代码格式化**:
```
/skills file-operations:format-files src/
```

---

## 常见问题

### Q: 如何更新技能？
**A**:
```bash
cd obsidian-skills
git pull origin main
cp -r skills/* .claude/
```

### Q: 如何删除技能？
**A**:
```bash
rm -rf .claude/<skill-name>/
```

### Q: 如何调试技能？
**A**:
1. 查看编辑器日志
2. 检查技能文件语法
3. 参考官方文档

### Q: 技能在多个编辑器中使用吗？
**A**: 是的，Claude Code、Cursor、Codium都支持

---

## 快速命令参考

### 开发阶段
```bash
# 分析项目结构
/skills code-analysis:analyze-structure src/

# 搜索特定模式
/skills code-search:find "bandwidth" src/

# 列出文件
/skills file-operations:list-files src/algorithms/
```

### 文档阶段
```bash
# 格式化文档
/skills obsidian-markdown:format README.md

# 添加公式
# 直接在文档中输入LaTeX公式

# 添加图表
# 输入```mermaid并粘贴图表代码
```

### 测试阶段
```bash
# 生成测试
/skills code-generation:generate-test src/algorithms/

# 重命名测试文件
/skills file-operations:rename-files tests/ test_old_*.py test_*.py
```

---

## 技术支持

### 官方资源
- [Obsidian Skills GitHub](https://github.com/kepano/obsidian-skills)
- [Agent Skills Spec](https://agentskills.io/specification)
- [Obsidian Skills Docs](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)

### 项目资源
- [GPU Calculator README](README.md)
- [部署指南](docs/DEPLOYMENT.md)
- [安装指南](docs/OBSIDIAN_SKILLS_INSTALLATION.md)
- [验证文档](docs/OBSIDIAN_SKILLS_VERIFICATION.md)

### 社区
- [GitHub Issues](https://github.com/kepano/obsidian-skills/issues)
- [GitHub Discussions](https://github.com/kepano/obsidian-skills/discussions)
- [Agentskills.io](https://agentskills.io)

---

**最后更新**: 2026年1月27日
