"""显存估算算法模块

支持模型参数、梯度、优化器状态和激活值的显存计算。
"""

from typing import Dict, Any, Optional
from core.types import Precision, OptimizerType, MemoryOptimization


# 精度对应的字节数（每个参数的字节数）
PRECISION_BYTES = {
    Precision.FP64: 8,  # 8 bytes
    Precision.FP32: 4,  # 4 bytes
    Precision.TF32: 4,  # 4 bytes
    Precision.FP16: 2,  # 2 bytes
    Precision.BF16: 2,  # 2 bytes
    Precision.FP8: 1,  # 1 byte
    Precision.INT8: 1,  # 1 byte
    Precision.INT4: 0.5,  # 0.5 byte
}


# 优化器状态倍数（相对于参数量）
OPTIMIZER_STATE_MULTIPLIER = {
    OptimizerType.SGD: 1.0,  # 动量：1×参数
    OptimizerType.ADAM: 2.0,  # 一阶矩 + 二阶矩：2×参数
    OptimizerType.ADAMW: 2.0,  # 同Adam
    OptimizerType.ADAGRAD: 1.0,  # 累积梯度平方：1×参数
    OptimizerType.RMSPROP: 1.0,  # 累积梯度平方：1×参数
}


def calculate_parameter_memory(
    parameters_billion: float, precision: Precision = Precision.FP16
) -> float:
    """计算参数显存

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        precision: 参数精度

    Returns:
        显存占用（单位：GB）
    """
    parameters = parameters_billion * 1e9
    bytes_per_param = PRECISION_BYTES.get(precision, 2)  # 默认FP16: 2 bytes
    memory_bytes = parameters * bytes_per_param
    memory_gb = memory_bytes / (1024**3)  # 使用1024进制
    return memory_gb


def calculate_gradient_memory(
    parameters_billion: float, precision: Precision = Precision.FP16
) -> float:
    """计算梯度显存

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        precision: 梯度精度（通常与参数精度相同）

    Returns:
        显存占用（单位：GB）
    """
    # 梯度与参数量相同
    return calculate_parameter_memory(parameters_billion, precision)


def calculate_optimizer_memory(
    parameters_billion: float,
    optimizer: OptimizerType = OptimizerType.ADAMW,
    precision: Optional[Precision] = None,
    param_precision: Precision = Precision.FP16,
    optimizer_precision: Precision = Precision.FP32,
    optimization: Optional[MemoryOptimization] = None,
) -> float:
    """计算优化器状态显存

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        optimizer: 优化器类型
        precision: （已废弃）优化器状态精度，请使用optimizer_precision
        param_precision: 参数精度（未使用，保留用于兼容性）
        optimizer_precision: 优化器状态精度（通常使用FP32）
        optimization: 显存优化策略

    Returns:
        显存占用（单位：GB）
    """
    # 向后兼容：如果提供了precision参数，使用它作为optimizer_precision
    if precision is not None:
        optimizer_precision = precision

    # 基础优化器状态内存
    parameters = parameters_billion * 1e9
    state_multiplier = OPTIMIZER_STATE_MULTIPLIER.get(optimizer, 2.0)
    bytes_per_param = PRECISION_BYTES.get(optimizer_precision, 4)  # 默认FP32: 4 bytes
    memory_bytes = parameters * state_multiplier * bytes_per_param

    # 应用显存优化
    if (
        optimization == MemoryOptimization.ZERO1
        or optimization == MemoryOptimization.ZERO2
    ):
        # ZeRO-1/2: 分片优化器状态
        memory_bytes /= 8  # 假设8卡，每卡保存1/8
    elif (
        optimization == MemoryOptimization.ZERO3
        or optimization == MemoryOptimization.FSDP
    ):
        # ZeRO-3/FSDP: 完全分片，优化器状态完全分片
        memory_bytes /= 8  # 假设8卡

    memory_gb = memory_bytes / (1024**3)  # 使用1024进制
    return memory_gb


def calculate_activation_memory(
    parameters_billion: float,
    batch_size: int,
    sequence_length: int = 2048,
    hidden_size: int = 8192,
    num_layers: int = 80,
    precision: Precision = Precision.FP16,
    optimization: Optional[MemoryOptimization] = None,
) -> float:
    """计算激活值显存

    这是一个简化估算。实际激活值显存取决于模型架构和中间层大小。

    公式：激活值 ≈ N × batch_size × sequence_length × hidden_size × precision_bytes

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        batch_size: 批次大小
        sequence_length: 序列长度
        hidden_size: 隐藏层维度
        num_layers: 层数
        precision: 激活值精度
        optimization: 显存优化策略

    Returns:
        显存占用（单位：GB）
    """
    parameters = parameters_billion * 1e9
    bytes_per_value = PRECISION_BYTES.get(precision, 2)  # 默认FP16: 2 bytes

    # 简化估算：每层的激活值
    activation_per_layer = batch_size * sequence_length * hidden_size * bytes_per_value

    # 总激活值（假设每层都有激活）
    total_activation = activation_per_layer * num_layers

    # 应用显存优化
    if optimization == MemoryOptimization.GRADIENT_CHECKPOINT:
        # 梯度检查点：以计算换取显存，显存节省约1/3
        total_activation /= 3

    memory_gb = total_activation / (1024**3)  # 使用1024进制
    return memory_gb


def calculate_total_memory(
    parameters_billion: float,
    batch_size: int,
    optimizer: OptimizerType = OptimizerType.ADAMW,
    param_precision: Precision = Precision.FP16,
    optimizer_precision: Precision = Precision.FP32,
    sequence_length: int = 2048,
    hidden_size: int = 8192,
    num_layers: int = 80,
    optimization: Optional[MemoryOptimization] = None,
) -> Dict[str, Any]:
    """计算总显存需求

    公式：总显存 = 参数 + 梯度 + 优化器 + 激活值

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        batch_size: 批次大小
        optimizer: 优化器类型
        param_precision: 参数精度
        optimizer_precision: 优化器状态精度
        sequence_length: 序列长度
        hidden_size: 隐藏层维度
        num_layers: 层数
        optimization: 显存优化策略

    Returns:
        包含各项显存计算的字典
    """
    # 计算各项显存
    param_memory = calculate_parameter_memory(parameters_billion, param_precision)
    grad_memory = calculate_gradient_memory(parameters_billion, param_precision)
    opt_memory = calculate_optimizer_memory(
        parameters_billion,
        optimizer=optimizer,
        optimizer_precision=optimizer_precision,
        optimization=optimization,
    )
    activation_memory = calculate_activation_memory(
        parameters_billion,
        batch_size,
        sequence_length,
        hidden_size,
        num_layers,
        param_precision,
        optimization,
    )

    # 总显存
    total_memory = param_memory + grad_memory + opt_memory + activation_memory

    # 添加额外开销（通信缓冲区、临时变量等，约10%）
    overhead_memory = total_memory * 0.1
    total_with_overhead = total_memory + overhead_memory

    return {
        "total_memory_gb": total_with_overhead,
        "breakdown": {
            "parameters_gb": param_memory,
            "gradients_gb": grad_memory,
            "optimizer_gb": opt_memory,
            "activations_gb": activation_memory,
            "overhead_gb": overhead_memory,
        },
        "percentage": {
            "parameters_pct": (param_memory / total_with_overhead) * 100,
            "gradients_pct": (grad_memory / total_with_overhead) * 100,
            "optimizer_pct": (opt_memory / total_with_overhead) * 100,
            "activations_pct": (activation_memory / total_with_overhead) * 100,
            "overhead_pct": (overhead_memory / total_with_overhead) * 100,
        },
        "configuration": {
            "parameters_billion": parameters_billion,
            "batch_size": batch_size,
            "optimizer": optimizer,
            "param_precision": param_precision,
            "optimizer_precision": optimizer_precision,
            "sequence_length": sequence_length,
            "hidden_size": hidden_size,
            "num_layers": num_layers,
            "optimization": optimization,
        },
    }


def estimate_max_batch_size(
    parameters_billion: float,
    available_memory_gb: float,
    optimizer: OptimizerType = OptimizerType.ADAMW,
    param_precision: Precision = Precision.FP16,
    optimizer_precision: Precision = Precision.FP32,
    sequence_length: int = 2048,
    hidden_size: int = 8192,
    num_layers: int = 80,
    optimization: Optional[MemoryOptimization] = None,
) -> Dict[str, Any]:
    """估算最大批次大小

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        available_memory_gb: 可用显存（单位：GB）
        optimizer: 优化器类型
        param_precision: 参数精度
        optimizer_precision: 优化器状态精度
        sequence_length: 序列长度
        hidden_size: 隐藏层维度
        num_layers: 层数
        optimization: 显存优化策略

    Returns:
        包含最大批次大小的字典
    """
    # 计算不包含激活值的固定显存
    param_memory = calculate_parameter_memory(parameters_billion, param_precision)
    grad_memory = calculate_gradient_memory(parameters_billion, param_precision)
    opt_memory = calculate_optimizer_memory(
        parameters_billion,
        optimizer=optimizer,
        optimizer_precision=optimizer_precision,
        optimization=optimization,
    )
    overhead_memory = (param_memory + grad_memory + opt_memory) * 0.1

    fixed_memory = param_memory + grad_memory + opt_memory + overhead_memory

    # 剩余显存用于激活值
    available_for_activation = available_memory_gb - fixed_memory

    if available_for_activation <= 0:
        return {
            "max_batch_size": 0,
            "feasible": False,
            "reason": "固定显存（参数+梯度+优化器）已超过可用显存",
        }

    # 估算激活值显存系数（每批次大小对应的显存）
    bytes_per_value = PRECISION_BYTES.get(param_precision, 2)
    activation_per_batch_per_layer = sequence_length * hidden_size * bytes_per_value
    activation_per_batch = activation_per_batch_per_layer * num_layers

    # 应用优化
    if optimization == MemoryOptimization.GRADIENT_CHECKPOINT:
        activation_per_batch /= 3

    # 计算最大批次大小（使用1024进制）
    max_batch_size = int(available_for_activation * (1024**3) / activation_per_batch)

    return {
        "max_batch_size": max_batch_size,
        "feasible": max_batch_size > 0,
        "breakdown": {
            "fixed_memory_gb": fixed_memory,
            "available_for_activation_gb": available_for_activation,
            "activation_per_batch_gb": activation_per_batch / (1024**3),
        },
    }


def check_memory_feasibility(
    parameters_billion: float, batch_size: int, gpu_memory_gb: float, **kwargs
) -> Dict[str, Any]:
    """检查显存可行性

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        batch_size: 批次大小
        gpu_memory_gb: GPU显存（单位：GB）
        **kwargs: 其他传递给calculate_total_memory的参数

    Returns:
        包含可行性检查结果的字典
    """
    memory_result = calculate_total_memory(parameters_billion, batch_size, **kwargs)

    required_memory = memory_result["total_memory_gb"]
    feasible = required_memory <= gpu_memory_gb
    margin = gpu_memory_gb - required_memory

    return {
        "feasible": feasible,
        "required_memory_gb": required_memory,
        "available_memory_gb": gpu_memory_gb,
        "margin_gb": margin,
        "usage_percentage": (required_memory / gpu_memory_gb) * 100,
        "memory_result": memory_result,
    }
