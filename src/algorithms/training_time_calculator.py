"""训练时间估算算法模块

根据GPU规格、并行策略和通信开销估算训练时间。
"""

from typing import Dict, Any, Optional
from core.types import ModelType, ParallelStrategy, Precision


# 模型类型对应的经验利用率
MODEL_UTILIZATION = {
    ModelType.LLM: {
        "low": 0.30,  # 最小利用率
        "medium": 0.35,  # 中等利用率
        "high": 0.40,  # 最大利用率
    },
    ModelType.CNN: {"low": 0.40, "medium": 0.45, "high": 0.50},
    ModelType.TRANSFORMER: {"low": 0.30, "medium": 0.35, "high": 0.40},
    ModelType.GENERAL: {"low": 0.35, "medium": 0.40, "high": 0.45},
}


# 精度对应的GPU FLOPs倍数
# 注意：这里的倍数与FLOPs计算器中的不同，因为这里考虑的是实际可用的计算性能
PRECISION_FLOPS_FACTOR = {
    Precision.FP64: 0.5,  # FP64计算速度较慢
    Precision.FP32: 1.0,
    Precision.TF32: 1.0,  # TF32和FP32类似
    Precision.FP16: 2.0,  # FP16可以用Tensor Core加速
    Precision.BF16: 2.0,  # BF16和FP16类似
    Precision.FP8: 4.0,  # FP8可以用Tensor Core加速
    Precision.INT8: 4.0,  # INT8可以用Tensor Core加速
}


def calculate_training_time(
    total_flops: float,
    gpu_tflops: float,
    num_gpus: int,
    model_type: ModelType = ModelType.LLM,
    precision: Precision = Precision.BF16,
    utilization_level: str = "medium",
    communication_overhead_ratio: float = 0.0,
) -> Dict[str, Any]:
    """计算训练时间

    公式：时间 = 总FLOPs / (GPU数量 × GPU_FLOPS × 利用率 × (1 - 通信开销))

    Args:
        total_flops: 总FLOPs
        gpu_tflops: 单GPU的FLOPs（单位：TFLOPS）
        num_gpus: GPU数量
        model_type: 模型类型
        precision: 计算精度
        utilization_level: 利用率级别（low/medium/high）
        communication_overhead_ratio: 通信开销比例（0-1）

    Returns:
        包含训练时间计算结果的字典
    """
    # 获取利用率
    utilization = MODEL_UTILIZATION.get(model_type, {}).get(utilization_level, 0.35)

    # 获取精度FLOPs因子
    precision_factor = PRECISION_FLOPS_FACTOR.get(precision, 1.0)

    # 实际GPU FLOPs（考虑精度）
    actual_gpu_tflops = gpu_tflops * precision_factor

    # 总有效计算能力
    total_effective_tflops = num_gpus * actual_gpu_tflops * utilization

    # 考虑通信开销
    if communication_overhead_ratio > 0:
        effective_tflops = total_effective_tflops * (1 - communication_overhead_ratio)
    else:
        effective_tflops = total_effective_tflops

    # 计算训练时间（秒）
    # 注意：total_flops单位是FLOPs，effective_tflops单位是TFLOPS = 10^12 FLOPS/s
    training_time_seconds = total_flops / (effective_tflops * 1e12)

    # 转换为更友好的单位
    training_time_hours = training_time_seconds / 3600
    training_time_days = training_time_hours / 24

    return {
        "training_time_seconds": training_time_seconds,
        "training_time_hours": training_time_hours,
        "training_time_days": training_time_days,
        "hours": training_time_hours,  # 向后兼容：简短别名
        "days": training_time_days,  # 向后兼容：简短别名
        "total_flops": total_flops,  # 向后兼容：顶层添加
        "num_gpus": num_gpus,  # 向后兼容：顶层添加
        "gpu_tflops": gpu_tflops,  # 向后兼容：顶层添加
        "utilization": utilization,
        "precision_factor": precision_factor,
        "communication_overhead_ratio": communication_overhead_ratio,
        "effective_tflops": effective_tflops,
        "parameters": {
            "total_flops": total_flops,
            "gpu_tflops": gpu_tflops,
            "num_gpus": num_gpus,
            "actual_gpu_tflops": actual_gpu_tflops,
        },
    }


def estimate_llm_training_time(
    parameters_billion: float,
    num_tokens: int,
    gpu_tflops: float,
    num_gpus: int,
    precision: Precision = Precision.BF16,
    utilization_level: str = "medium",
    communication_overhead_ratio: float = 0.0,
) -> Dict[str, Any]:
    """估算LLM训练时间

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        num_tokens: 训练token数量
        gpu_tflops: 单GPU的FLOPs（单位：TFLOPS）
        num_gpus: GPU数量
        precision: 计算精度
        utilization_level: 利用率级别
        communication_overhead_ratio: 通信开销比例

    Returns:
        包含训练时间计算结果的字典
    """
    # 计算总FLOPs（Transformer模型公式：6 × N × D）
    from .flops_calculator import (
        calculate_flops_transformer,
        Precision as FlopsPrecision,
    )

    flops_result = calculate_flops_transformer(
        parameters_billion=parameters_billion,
        num_tokens=num_tokens,
        precision=FlopsPrecision(precision.value),
    )

    total_flops = flops_result["actual_flops"]

    # 计算训练时间
    return calculate_training_time(
        total_flops=total_flops,
        gpu_tflops=gpu_tflops,
        num_gpus=num_gpus,
        model_type=ModelType.LLM,
        precision=precision,
        utilization_level=utilization_level,
        communication_overhead_ratio=communication_overhead_ratio,
    )


def estimate_parallel_training_time(
    total_flops: float,
    gpu_tflops: float,
    num_gpus: int,
    parallel_strategy: ParallelStrategy = ParallelStrategy.DP,
    num_layers: int = 80,
    precision: Precision = Precision.BF16,
    interconnect_bandwidth_gbps: float = 900.0,
    utilization_level: str = "medium",
) -> Dict[str, Any]:
    """估算并行训练时间（包含通信开销）

    Args:
        total_flops: 总FLOPs
        gpu_tflops: 单GPU的FLOPs（单位：TFLOPS）
        num_gpus: GPU数量
        parallel_strategy: 并行策略
        num_layers: 模型层数（用于TP/PP估算）
        precision: 计算精度
        interconnect_bandwidth_gbps: 互联带宽（单位：GB/s）
        utilization_level: 利用率级别

    Returns:
        包含训练时间计算结果的字典
    """
    # 计算通信频率乘数
    freq_multiplier = _get_communication_frequency_multiplier(
        parallel_strategy, num_layers, num_gpus
    )

    # 计算通信数据量（简化估算）
    # 假设每层每步需要通信的数据量约为模型参数的10%
    parameters_bytes = (
        total_flops / (6 * 1e12) * 2
    )  # 粗略估算：FLOPs / 6 ≈ tokens，tokens × 2 bytes ≈ 参数量
    comm_data_per_step = parameters_bytes * 0.1 * freq_multiplier

    # 计算通信时间（秒）
    comm_bandwidth_bytes_per_sec = interconnect_bandwidth_gbps * 1e9 / 8  # GB/s -> B/s
    comm_time_per_step = comm_data_per_step / comm_bandwidth_bytes_per_sec

    # 计算计算时间（秒）
    calc_time_per_step = total_flops / (
        num_gpus * gpu_tflops * 1e12 * 0.35
    )  # 使用中等利用率

    # 计算通信开销比例
    if calc_time_per_step > 0:
        communication_overhead_ratio = comm_time_per_step / (
            calc_time_per_step + comm_time_per_step
        )
    else:
        communication_overhead_ratio = 0.0

    # 计算总训练时间
    time_result = calculate_training_time(
        total_flops=total_flops,
        gpu_tflops=gpu_tflops,
        num_gpus=num_gpus,
        model_type=ModelType.LLM,
        precision=precision,
        utilization_level=utilization_level,
        communication_overhead_ratio=communication_overhead_ratio,
    )

    # 添加并行策略信息
    time_result["parallel_strategy"] = {
        "strategy": parallel_strategy,
        "freq_multiplier": freq_multiplier,
        "comm_time_per_step_ms": comm_time_per_step * 1000,
        "calc_time_per_step_ms": calc_time_per_step * 1000,
        "communication_overhead_ratio": communication_overhead_ratio,
        "interconnect_bandwidth_gbps": interconnect_bandwidth_gbps,
    }

    return time_result


def _get_communication_frequency_multiplier(
    parallel_strategy: ParallelStrategy, num_layers: int, num_gpus: int
) -> float:
    """获取通信频率乘数

    不同并行策略的通信频率不同：
    - DP: 每step同步一次（freq_multiplier = 1.0）
    - TP: 每层同步（freq_multiplier = num_layers）
    - PP: 每层同步（freq_multiplier = num_layers / num_gpus）
    - EP: 每步同步（freq_multiplier = 1.0）
    - 混合: 根据具体配置

    Args:
        parallel_strategy: 并行策略
        num_layers: 模型层数
        num_gpus: GPU数量

    Returns:
        通信频率乘数
    """
    if parallel_strategy == ParallelStrategy.DP:
        return 1.0
    elif parallel_strategy == ParallelStrategy.TP:
        return float(num_layers)
    elif parallel_strategy == ParallelStrategy.PP:
        return float(num_layers) / float(num_gpus)
    elif parallel_strategy == ParallelStrategy.EP:
        return 1.0
    elif parallel_strategy == ParallelStrategy.HYBRID:
        # 混合并行：假设DP+TP
        # TP每层同步，DP每step同步
        return float(num_layers)
    else:
        return 1.0


def compare_training_time(
    total_flops: float,
    gpu_options: list[Dict[str, Any]],
    num_gpus_per_config: list[int],
    parallel_strategies: list[ParallelStrategy],
) -> Dict[str, Any]:
    """对比不同GPU配置的训练时间

    Args:
        total_flops: 总FLOPs
        gpu_options: GPU选项列表，每个包含{"name": str, "tflops": float}
        num_gpus_per_config: 每个配置的GPU数量列表
        parallel_strategies: 并行策略列表

    Returns:
        包含训练时间对比结果的字典
    """
    results = []

    for gpu in gpu_options:
        for num_gpus in num_gpus_per_config:
            for strategy in parallel_strategies:
                # 计算训练时间
                time_result = estimate_parallel_training_time(
                    total_flops=total_flops,
                    gpu_tflops=gpu["tflops"],
                    num_gpus=num_gpus,
                    parallel_strategy=strategy,
                    num_layers=80,  # 默认层数
                    precision=Precision.BF16,
                    interconnect_bandwidth_gbps=gpu.get(
                        "interconnect_bandwidth", 900.0
                    ),
                    utilization_level="medium",
                )

                results.append(
                    {
                        "gpu_name": gpu["name"],
                        "num_gpus": num_gpus,
                        "parallel_strategy": strategy,
                        "training_time_hours": time_result["training_time_hours"],
                        "training_time_days": time_result["training_time_days"],
                        "efficiency": 1.0
                        - time_result["parallel_strategy"][
                            "communication_overhead_ratio"
                        ],
                    }
                )

    # 按训练时间排序
    results.sort(key=lambda x: x["training_time_hours"])

    return {
        "comparison_results": results,
        "best_config": results[0] if results else None,
        "total_options": len(results),
    }
