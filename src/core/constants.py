"""常量定义

集中管理所有魔法数字和配置常量。
"""

from .types import BandwidthLevel, Precision, ParallelStrategy


# ============================================================
# 带宽相关常量
# ============================================================

# 带宽等级对应的带宽阈值（GB/s）
BANDWIDTH_THRESHOLDS = {
    BandwidthLevel.L1: 900.0,  # NVLink 5.0
    BandwidthLevel.L2: 600.0,  # NVLink 4.0
    BandwidthLevel.L3: 300.0,  # NVLink 3.0
    BandwidthLevel.L4: 400.0,  # HCCS
    BandwidthLevel.L5: 700.0,  # MetaXLink
    BandwidthLevel.L6: 128.0,  # PCIe 5.0
}


# 带宽等级对应的效率评分（0-100）
# 基准：L1 = 100%, L6 = 50%
BANDWIDTH_EFFICIENCY_SCORE = {
    BandwidthLevel.L1: 100.0,  # 完美
    BandwidthLevel.L2: 95.0,  # 优秀
    BandwidthLevel.L3: 85.0,  # 良好
    BandwidthLevel.L4: 90.0,  # 优秀
    BandwidthLevel.L5: 92.0,  # 优秀
    BandwidthLevel.L6: 50.0,  # 一般，可能成为瓶颈
}


# 并行策略对带宽的敏感度（越高越敏感）
# TP > PP > DP
STRATEGY_BANDWIDTH_SENSITIVITY = {
    ParallelStrategy.TP: 3.0,  # TP最敏感
    ParallelStrategy.PP: 2.0,  # PP次之
    ParallelStrategy.DP: 1.0,  # DP相对较低
    ParallelStrategy.EP: 1.5,  # EP中等
    ParallelStrategy.HYBRID: 2.5,  # 混合策略较高
}


# ============================================================
# 精度相关常量
# ============================================================

# 精度对应的FLOPs倍数
# FP32为基准，其他精度相对于FP32的效率
PRECISION_FLOPS_MULTIPLIER = {
    Precision.FP64: 0.5,  # FP64计算量是FP32的一半（因为数值精度高）
    Precision.FP32: 1.0,
    Precision.TF32: 1.0,  # TF32和FP32相同
    Precision.FP16: 2.0,  # FP16可以用Tensor Core加速，2倍于FP32
    Precision.BF16: 2.0,  # BF16和FP16类似
    Precision.FP8: 4.0,  # FP8可以用Tensor Core加速，4倍于FP32
    Precision.INT8: 4.0,  # INT8可以用Tensor Core加速，4倍于FP32
    Precision.INT4: 8.0,  # INT4可以用Tensor Core加速，8倍于FP32
}


# ============================================================
# GPU利用率相关常量
# ============================================================

# 不同利用率级别对应的利用率范围（0-1）
UTILIZATION_RANGES = {
    "very_low": (0.20, 0.30),
    "low": (0.30, 0.40),
    "medium": (0.40, 0.50),
    "high": (0.50, 0.60),
    "very_high": (0.60, 0.70),
}


# 不同模型类型的默认利用率
DEFAULT_UTILIZATION = {
    "llm_single_gpu": 0.35,  # LLM单卡
    "llm_nvlink": 0.40,  # LLM多卡NVLink
    "llm_pcie": 0.30,  # LLM多卡PCIe
    "cnn_single": 0.45,  # CNN单卡
    "cnn_multi": 0.50,  # CNN多卡
    "small_model": 0.55,  # 小模型
}


# ============================================================
# 显存相关常量
# ============================================================

# 优化器状态倍数
OPTIMIZER_STATE_MULTIPLIER = {
    "sgd": 0,
    "adam": 2,
    "adamw": 2,
    "rmsprop": 1,
    "adagrad": 1,
}


# 显存碎片化开销（额外20%）
MEMORY_FRAGMENTATION_OVERHEAD = 0.20


# ============================================================
# 通信相关常量
# ============================================================

# 不同并行策略的通信频率乘数
# 值越大，通信越频繁
PARALLELISM_FREQUENCY_MULTIPLIER = {
    ParallelStrategy.DP: 1.0,  # 每step同步一次
    ParallelStrategy.TP: 80.0,  # 每层同步（假设80层）
    ParallelStrategy.PP: 10.0,  # 每个micro-batch同步（假设8卡，80层）
    ParallelStrategy.EP: 1.0,  # 每step同步一次
    ParallelStrategy.HYBRID: 40.0,  # 混合策略
}


# ============================================================
# 互联技术映射
# ============================================================

# 互联类型对应的带宽等级映射
INTERCONNECT_TO_LEVEL = {
    "nvlink": {
        900.0: BandwidthLevel.L1,
        600.0: BandwidthLevel.L2,
        300.0: BandwidthLevel.L3,
    },
    "hccs": {400.0: BandwidthLevel.L4},
    "metaxlink": {700.0: BandwidthLevel.L5},
    "pcie": {
        128.0: BandwidthLevel.L6,  # PCIe 5.0
        64.0: BandwidthLevel.L6,  # PCIe 4.0
        32.0: BandwidthLevel.L6,  # PCIe 3.0
    },
}
