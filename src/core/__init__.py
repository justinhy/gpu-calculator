"""核心类型和常量定义模块

这个模块提供了整个项目中使用的统一类型定义和常量。
避免在各个子模块中重复定义相同的枚举类型。

设计哲学：
- 单一真相源（Single Source of Truth）
- 类型定义集中管理
- 避免命名空间污染
"""

from .types import (
    Precision,
    ModelType,
    ParallelStrategy,
    InterconnectType,
    BandwidthLevel,
    OptimizerType,
    MemoryOptimization,
    UtilizationLevel,
)

from .constants import (
    BANDWIDTH_THRESHOLDS,
    BANDWIDTH_EFFICIENCY_SCORE,
    STRATEGY_BANDWIDTH_SENSITIVITY,
    PRECISION_FLOPS_MULTIPLIER,
)

__all__ = [
    # 枚举类型
    "Precision",
    "ModelType",
    "ParallelStrategy",
    "InterconnectType",
    "BandwidthLevel",
    "OptimizerType",
    "MemoryOptimization",
    "UtilizationLevel",
    # 常量
    "BANDWIDTH_THRESHOLDS",
    "BANDWIDTH_EFFICIENCY_SCORE",
    "STRATEGY_BANDWIDTH_SENSITIVITY",
    "PRECISION_FLOPS_MULTIPLIER",
]
