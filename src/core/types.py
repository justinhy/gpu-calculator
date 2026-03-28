"""统一类型定义

避免在各个模块中重复定义相同的枚举类型。
所有枚举类型应该从这里导入。
"""

from enum import Enum
from typing import Optional


# ============================================================
# 计算精度相关
# ============================================================

class Precision(str, Enum):
    """计算精度类型

    不同精度对FLOPs计算的影响：
    - FP64: 0.5x (数值精度高，但计算量减半)
    - FP32: 1.0x (基准)
    - TF32: 1.0x (与FP32相同)
    - FP16: 2.0x (Tensor Core加速)
    - BF16: 2.0x (与FP16类似)
    - FP8: 4.0x (Tensor Core加速)
    - INT8: 4.0x (Tensor Core加速)
    - INT4: 8.0x (Tensor Core加速)
    """

    FP64 = "fp64"
    FP32 = "fp32"
    TF32 = "tf32"
    FP16 = "fp16"
    BF16 = "bf16"
    FP8 = "fp8"
    INT8 = "int8"
    INT4 = "int4"


# ============================================================
# 模型类型相关
# ============================================================

class ModelType(str, Enum):
    """模型架构类型

    不同架构的FLOPs计算公式不同：
    - Transformer: 总FLOPs = 6 × N × D
    - CNN/RNN/General: 总FLOPs = FLOPs_per_forward × (1 + backward_ratio) × epochs × samples
    """

    TRANSFORMER = "transformer"
    CNN = "cnn"
    RNN = "rnn"
    GENERAL = "general"
    LLM = "llm"  # Large Language Model


# ============================================================
# 并行策略相关
# ============================================================

class ParallelStrategy(str, Enum):
    """并行训练策略

    不同策略对带宽的敏感度不同：
    - TP (Tensor Parallelism): 极高敏感度，每层后同步
    - PP (Pipeline Parallelism): 高敏感度，每个micro-batch同步
    - EP (Expert Parallelism): 极高敏感度，expert选择时同步
    - DP (Data Parallelism): 中等敏感度，每个step后同步
    - HYBRID: 混合策略
    """

    DP = "dp"  # 数据并行
    TP = "tp"  # 张量并行
    PP = "pp"  # 流水线并行
    EP = "ep"  # 专家并行（MoE）
    HYBRID = "hybrid"  # 混合并行


# ============================================================
# GPU互联相关
# ============================================================

class InterconnectType(str, Enum):
    """GPU卡间互联技术

    不同互联技术的带宽差异巨大：
    - NVLink 5.0: 900 GB/s (最快)
    - NVLink 4.0: 600 GB/s
    - NVLink 3.0: 300 GB/s
    - HCCS: 400 GB/s (华为昇腾)
    - MetaXLink: 700 GB/s (沐曦)
    - PCIe 5.0: 128 GB/s
    - InfiniBand HDR: 200 GB/s (跨节点网络)
    - Ethernet 100GbE: 12.5 GB/s (跨节点网络)
    """

    NVLINK = "nvlink"
    HCCS = "hccs"
    METAXLINK = "metaxlink"
    PCIE = "pcie"
    INFINIBAND = "infiniband"
    ETHERNET = "ethernet"
    UNKNOWN = "unknown"


class BandwidthLevel(str, Enum):
    """带宽等级

    将复杂的互联技术映射为清晰的等级体系：
    - L1: NVLink 5.0 (900 GB/s) - 完美
    - L2: NVLink 4.0 (600 GB/s) - 优秀
    - L3: NVLink 3.0 (300 GB/s) - 良好
    - L4: HCCS (400 GB/s) - 优秀
    - L5: MetaXLink (700 GB/s) - 优秀
    - L6: PCIe 5.0 (128 GB/s) - 一般，可能成为瓶颈
    """

    L1 = "L1"  # NVLink 5.0 (900 GB/s)
    L2 = "L2"  # NVLink 4.0 (600 GB/s)
    L3 = "L3"  # NVLink 3.0 (300 GB/s)
    L4 = "L4"  # HCCS (400 GB/s)
    L5 = "L5"  # MetaXLink (700 GB/s)
    L6 = "L6"  # PCIe 5.0 (128 GB/s)


# ============================================================
# 优化器相关
# ============================================================

class OptimizerType(str, Enum):
    """优化器类型

    不同优化器对显存的需求不同：
    - SGD: 无额外状态 (0x参数量)
    - Adam: 2倍参数量 (一阶矩 + 二阶矩)
    - AdamW: 2倍参数量
    - RMSprop: 1倍参数量 (二阶矩)
    """

    SGD = "sgd"
    ADAM = "adam"
    ADAMW = "adamw"
    RMSPROP = "rmsprop"
    ADAGRAD = "adagrad"


# ============================================================
# 显存优化相关
# ============================================================

class MemoryOptimization(str, Enum):
    """显存优化策略

    不同优化策略的显存节省效果不同：
    - ZERO1: 优化器状态分片
    - ZERO2: 优化器 + 梯度分片
    - ZERO3: 优化器 + 梯度 + 参数分片
    - FSDP: 完全分片数据并行
    - GRADIENT_CHECKPOINT: 梯度检查点（以计算换显存）
    """

    ZERO1 = "zero1"
    ZERO2 = "zero2"
    ZERO3 = "zero3"
    FSDP = "fsdp"
    GRADIENT_CHECKPOINT = "gradient_checkpoint"


# ============================================================
# GPU利用率相关
# ============================================================

class UtilizationLevel(str, Enum):
    """GPU利用率级别

    不同模型和训练场景的GPU利用率不同：
    - very_low: 20-30% (小模型、低batch size)
    - low: 30-40% (LLM训练单卡)
    - medium: 40-50% (LLM训练多卡NVLink)
    - high: 50-60% (CNN训练)
    - very_high: 60-70% (小模型训练)
    """

    VERY_LOW = "very_low"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


# ============================================================
# 辅助函数
# ============================================================

def get_precision_bytes(precision: Precision) -> int:
    """获取精度对应的字节数"""
    mapping = {
        Precision.FP64: 8,
        Precision.FP32: 4,
        Precision.TF32: 4,
        Precision.FP16: 2,
        Precision.BF16: 2,
        Precision.FP8: 1,
        Precision.INT8: 1,
        Precision.INT4: 0.5,  # 半字节
    }
    return mapping.get(precision, 4)


def get_bandwidth_level_by_bandwidth(interconnect_type: str, bandwidth_gbps: float) -> BandwidthLevel:
    """根据带宽获取带宽等级"""
    interconnect_lower = interconnect_type.lower()

    if "nvlink" in interconnect_lower:
        if bandwidth_gbps >= 900:
            return BandwidthLevel.L1
        elif bandwidth_gbps >= 600:
            return BandwidthLevel.L2
        else:
            return BandwidthLevel.L3
    elif "hccs" in interconnect_lower:
        return BandwidthLevel.L4
    elif "metaxlink" in interconnect_lower:
        return BandwidthLevel.L5
    else:  # PCIe or unknown
        return BandwidthLevel.L6
