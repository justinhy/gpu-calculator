# Obsidian-Skills 安装指南

**项目名称**: Obsidian Agent Skills  
**作者**: Kepano  
**仓库地址**: https://github.com/kepano/obsidian-skills  
**版本**: v1.0

---

## 什么是Obsidian-Skills?

Obsidian-Skills是一个为Obsidian AI助手（Claude Code、Cursor、Codex等）设计的技能系统。它遵循[Agent Skills Specification](https://agentskills.io/specification)，可以让AI助手执行特定的代码任务。

### 主要特性
- 📁 结构化的技能目录
- 🤖 自动化代码生成
- 🔄 遵循agentskills.io规范
- 🎯 专门针对代码任务优化

---

## 安装方法

### 方法1: Obsidian Marketplace安装（推荐）

**适用场景**: 使用Obsidian官方插件管理器

**步骤**:

1. 打开Obsidian
2. 进入设置 → 社区插件
3. 点击"浏览"按钮
4. 搜索 "obsidian-skills" 或 "kepano/obsidian-skills"
5. 点击"安装"
6. 重启Obsidian

**验证安装**:
- 在设置中应该看到"Agent Skills"插件
- 或者在命令面板中输入`/plugin list`

---

### 方法2: Claude Code安装

**适用场景**: 使用Claude Code编辑器

**步骤**:

#### 方式A: Marketplace安装（推荐）

1. 打开Claude Code
2. 进入命令面板（Cmd/Ctrl + Shift + P）
3. 输入以下命令：

```bash
/plugin marketplace add kepano/obsidian-skills
```

4. 等待安装完成
5. 重启Claude Code

#### 方式B: 手动安装

1. 克隆或下载obsidian-skills仓库

```bash
# 克隆仓库
git clone https://github.com/kepano/obsidian-skills.git
```

2. 将`skills/`目录复制到你的Obsidian vault的根目录
   - 或者复制到vault中的`/.claude/`文件夹（如果存在）

**目录结构应该是**：
```
your-vault/
├── skills/
│   ├── __init__.py
│   ├── file-operations/
│   ├── code-search/
│   └── ...
└── 你的笔记.md
```

3. 在Claude Code中重新加载vault

---

### 方法3: Cursor安装

**适用场景**: 使用Cursor编辑器

**步骤**:

1. 克隆或下载obsidian-skills仓库

```bash
git clone https://github.com/kepano/obsidian-skills.git
```

2. 将`skills/`目录复制到Cursor的skills路径
   - Windows: `C:\Users\<username>\.cursor\skills\`
   - Mac/Linux: `~/.cursor/skills/`

3. 重启Cursor编辑器

---

### 方法4: Codex安装

**适用场景**: 使用Codex编辑器

**步骤**:

1. 克隆或下载obsidian-skills仓库

```bash
git clone https://github.com/kepano/obsidian-skills.git
```

2. 将`skills/`目录复制到Codex的skills路径
   - Windows: `C:\Users\<username>\.codex\skills\`
   - Mac/Linux: `~/.codex/skills/`

3. 重启Codex编辑器

---

## 验证安装

### 检查技能是否可用

在AI助手中测试技能：

**Claude Code**:
```
/skills list
```

**Cursor**:
- 打开AI助手
- 输入"列出所有可用的技能"

**Codex**:
- 打开AI面板
- 查看已安装的技能

### 测试基本功能

尝试以下命令测试技能是否正常工作：

**文件操作技能**:
```
/skills file-operations:list-files src/
```

**代码搜索技能**:
```
/skills code-search:find "import requests" src/
```

**批量重命名**:
```
/skills file-operations:rename-files src/ *.py *_old.py
```

---

## GPU Calculator项目集成

### 将obsidian-skills与GPU Calculator结合

由于GPU Calculator是一个Python项目，obsidian-skills可以：

1. **代码理解**
   - 自动分析项目结构
   - 识别算法模块
   - 提取关键函数

2. **代码生成**
   - 根据需求生成代码
   - 遵循项目代码风格
   - 自动添加文档注释

3. **代码优化**
   - 分析性能瓶颈
   - 建议优化方案
   - 重构建议

4. **测试生成**
   - 自动生成测试用例
   - 测试覆盖率分析

### 使用示例

**场景1: 分析GPU Calculator代码结构**

在AI助手中输入：
```
/skills code-analysis:analyze-structure src/
```

**场景2: 为新功能生成代码**

在AI助手中输入：
```
/skills code-generation:generate
创建一个新的算法模块，用于计算GPU的功耗效率
包含以下功能：
1. 根据TDP和性能计算效率分数
2. 支持不同负载类型
3. 输出JSON格式结果
```

**场景3: 搜索特定模式**

在AI助手中输入：
```
/skills code-search:find "bandwidth" src/algorithms/
```

---

## 常用技能命令

### 文件操作

```
# 列出文件
/skills file-operations:list-files src/

# 批量重命名
/skills file-operations:rename-files src/ *.py *_old.py

# 创建目录结构
/skills file-operations:create-directory src/algorithms/new_module/ tests/

# 删除文件
/skills file-operations:delete-files src/temp/
```

### 代码搜索

```
# 搜索导入
/skills code-search:find "import requests" src/

# 搜索函数定义
/skills code-search:find "def calculate" src/algorithms/

# 搜索类定义
/skills code-search:find "class.*GPU" src/
```

### 代码生成

```
# 生成新函数
/skills code-generation:generate-function
创建一个函数来计算GPU的总成本
参数：gpu_id, num_gpus, hours
返回：总成本

# 生成测试用例
/skills code-generation:generate-test
为calculate_total_memory函数生成单元测试
```

### 代码分析

```
# 分析代码结构
/skills code-analysis:analyze-structure src/algorithms/

# 分析依赖关系
/skills code-analysis:analyze-dependencies src/

# 分析复杂度
/skills code-analysis:analyze-complexity src/
```

---

## 故障排查

### 问题1: 技能未被识别

**症状**: 输入`/skills`命令没有响应

**解决方案**:
1. 检查插件是否已安装
2. 重启编辑器
3. 检查skills目录是否在正确位置
4. 查看编辑器日志

### 问题2: 技能执行失败

**症状**: 技能命令返回错误

**解决方案**:
1. 检查Python环境是否正确配置
2. 确保所有依赖已安装
3. 查看编辑器的错误日志
4. 尝试使用不同的技能命令

### 问题3: Claude Code中技能不工作

**症状**: Claude Code无法识别技能命令

**解决方案**:
1. 确保使用Claude Code最新版本
2. 检查`.claude/`目录是否在vault根目录
3. 重启Claude Code
4. 尝试Marketplace安装方式

---

## 高级配置

### 自定义技能

你可以根据GPU Calculator项目的需求创建自定义技能：

1. 在vault的`skills/`目录创建新文件
2. 遵循agentskills.io规范
3. 编写技能逻辑

**示例技能文件结构**:

```python
# skills/gpu_calculator_analyzer.py
from typing import Dict, List, Any
from dataclasses import dataclass

@dataclass
class SkillConfig:
    name: str = "gpu_calculator_analyzer"
    description: str = "Analyze GPU Calculator project structure"
    version: str = "1.0"
    author: str = "your-name"

def analyze_gpu_calculator(project_path: str) -> Dict[str, Any]:
    """
    分析GPU Calculator项目结构
    
    Args:
        project_path: 项目路径
        
    Returns:
        分析结果字典
    """
    # 实现分析逻辑
    return {
        "algorithms": ["flops", "memory", "training_time", "bandwidth"],
        "modules": count,
        "test_coverage": coverage_percentage,
    }
```

### 集成到工作流

将obsidian-skills集成到日常开发工作流：

1. **代码审查**：使用技能快速理解代码
2. **重构辅助**：使用技能识别重构机会
3. **文档生成**：自动生成API文档
4. **测试生成**：快速创建测试用例

---

## 最佳实践

### 1. 持续更新技能

定期更新obsidian-skills以获得最新功能和修复：

```bash
cd obsidian-skills
git pull origin main
```

### 2. 使用技能模板

创建项目特定的技能模板，提高开发效率：

```
skills/
├── templates/
│   ├── algorithm_template.py
│   ├── api_endpoint_template.py
│   └── test_template.py
└── custom_skills/
    ├── gpu_calculator_specific.py
    └── project_analyzer.py
```

### 3. 结合其他工具

将obsidian-skills与其他开发工具结合使用：
- **Pre-commit hooks**: 自动运行代码格式化
- **CI/CD**: 集成测试和部署
- **Documentation**: 自动生成API文档

---

## 支持和文档

### 官方文档
- [Obsidian Agent Skills Overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Agent Skills Specification](https://agentskills.io/specification)
- [Obsidian Skills GitHub](https://github.com/kepano/obsidian-skills)

### 社区资源
- [GitHub Issues](https://github.com/kepano/obsidian-skills/issues)
- [GitHub Discussions](https://github.com/kepano/obsidian-skills/discussions)
- [Agentskills.io](https://agentskills.io)

---

## 快速参考

### Claude Code命令

```bash
# 列出所有技能
/skills list

# 查看技能详情
/skills show <skill-name>

# 执行技能
/skills <skill-name> <args>

# Marketplace操作
/plugin marketplace add <repo>
/plugin install <plugin>
/plugin update <plugin>
/plugin remove <plugin>
```

### Cursor命令

- 打开AI助手
- 输入"列出技能"或"skills list"
- 选择要执行的技能
- 提供必要的参数

### Codex命令

- 打开AI面板
- 查看已安装的技能
- 选择技能并执行

---

## 总结

Obsidian-Skills是一个强大的AI助手工具，可以显著提高GPU Calculator项目的开发效率。

### 关键优势
- 🤖 自动化代码任务
- 🎯 专门针对代码优化
- 🔄 遵循行业规范
- 🚀 提高开发速度

### 推荐安装方式
- Claude Code用户：Marketplace安装
- Cursor用户：手动安装到skills目录
- Codex用户：手动安装到skills目录

### 下一步
1. 安装obsidian-skills
2. 熟悉常用命令
3. 为GPU Calculator创建自定义技能
4. 集成到开发工作流

---

**文档版本**: v1.0  
**最后更新**: 2026年1月27日  
**适用版本**: Obsidian-Skills v1.0+
