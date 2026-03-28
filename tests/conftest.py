"""Pytest配置

自动添加src目录到Python路径，确保测试可以正确导入模块。
"""

import sys
from pathlib import Path


# 添加src目录到Python路径
src_dir = Path(__file__).parent.parent / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))
