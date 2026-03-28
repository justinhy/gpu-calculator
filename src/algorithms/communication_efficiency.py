"""通信效率估算算法模块

评估不同并行策略的通信效率对训练时间的影响。
"""

from typing import Dict, Any, Optional, List
from core.types import ParallelStrategy, InterconnectType


# 互联类型对应的带宽（GB/s）
INTERCONNECT_BANDWIDTH = {
    InterconnectType.NVLINK: {
        "nvlink_5.0": 900.0,
        "nvlink_4.0": 600.0,
        "nvlink_3.0": 300.0,
        "default": 600.0,
    },
    InterconnectType.HCCS: {"hccs": 400.0, "default": 400.0},
    InterconnectType.METAXLINK: {"metaxlink": 700.0, "default": 700.0},
    InterconnectType.PCIE: {
        "pcie_5.0": 128.0,
        "pcie_4.0": 64.0,
        "pcie_3.0": 32.0,
        "default": 64.0,
    },
    InterconnectType.INFINIBAND: {
        "hdr": 200.0,  # HDR (HDR100/200 Gb/s)
        "edr": 100.0,  # EDR (100 Gb/s)
        "fdr": 56.0,  # FDR (56 Gb/s)
        "default": 100.0,
    },
    InterconnectType.ETHERNET: {
        "100gbe": 12.5,  # 100Gb/s = 12.5GB/s
        "40gbe": 5.0,  # 40Gb/s = 5GB/s
        "25gbe": 3.125,  # 25Gb/s = 3.125GB/s
        "10gbe": 1.25,  # 10Gb/s = 1.25GB/s
        "default": 12.5,
    },
}


# 并行策略的通信频率乘数
STRATEGY_FREQ_MULTIPLIER = {
    ParallelStrategy.DP: 1.0,  # DP: 每step同步一次
    ParallelStrategy.TP: None,  # TP: 每层同步（取决于层数）
    ParallelStrategy.PP: None,  # PP: 每层同步（取决于层数/GPU数）
    ParallelStrategy.EP: 1.0,  # EP: 每step同步一次
    ParallelStrategy.HYBRID: None,  # 混合: 取决于具体配置
}


# 并行策略的通信数据量倍数（相对于参数量）
STRATEGY_COMM_DATA_MULTIPLIER = {
    ParallelStrategy.DP: 0.1,  # DP: 梯度聚合，约10%参数量
    ParallelStrategy.TP: 0.2,  # TP: 激活值/中间结果，约20%参数量
    ParallelStrategy.PP: 0.15,  # PP: 激活值传递，约15%参数量
    ParallelStrategy.EP: 0.3,  # EP: 专家路由，约30%参数量
    ParallelStrategy.HYBRID: 0.25,  # 混合: 综合考虑
}


def get_communication_frequency_multiplier(
    strategy: ParallelStrategy, num_layers: int = 80, num_gpus: int = 8
) -> float:
    """获取通信频率乘数

    Args:
        strategy: 并行策略
        num_layers: 模型层数
        num_gpus: GPU数量

    Returns:
        通信频率乘数
    """
    if strategy == ParallelStrategy.DP:
        return 1.0
    elif strategy == ParallelStrategy.TP:
        # TP: 每层同步一次
        return float(num_layers)
    elif strategy == ParallelStrategy.PP:
        # PP: 每层同步一次，但分片到多GPU
        return float(num_layers) / float(num_gpus)
    elif strategy == ParallelStrategy.EP:
        # EP: 每step同步一次
        return 1.0
    elif strategy == ParallelStrategy.HYBRID:
        # 混合: 假设DP+TP，使用TP的频率
        return float(num_layers)
    else:
        return 1.0


def get_communication_data_size(
    parameters_billion: float,
    strategy: ParallelStrategy,
    sequence_length: int = 2048,
    batch_size: int = 1,
    hidden_size: int = 8192,
    precision_bytes: float = 2.0,
) -> float:
    """获取通信数据量（字节）

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        strategy: 并行策略
        sequence_length: 序列长度
        batch_size: 批次大小
        hidden_size: 隐藏层维度
        precision_bytes: 每个值的字节数

    Returns:
        通信数据量（字节）
    """
    # 基础通信数据量（基于参数量）
    parameters = parameters_billion * 1e9
    base_data = parameters * STRATEGY_COMM_DATA_MULTIPLIER.get(strategy, 0.1)

    # 根据策略调整
    if strategy == ParallelStrategy.TP:
        # TP: 通信数据与激活值相关
        activation_data = batch_size * sequence_length * hidden_size * precision_bytes
        return max(base_data, activation_data)
    elif strategy == ParallelStrategy.PP:
        # PP: 通信数据与激活值相关
        activation_data = batch_size * sequence_length * hidden_size * precision_bytes
        return max(base_data, activation_data)
    else:
        return base_data


def calculate_communication_time(
    data_size_bytes: float, bandwidth_gbps: float, num_communications: int = 1
) -> float:
    """计算通信时间（秒）

    Args:
        data_size_bytes: 通信数据量（字节）
        bandwidth_gbps: 带宽（单位：GB/s）
        num_communications: 通信次数

    Returns:
        通信时间（秒）
    """
    # 带宽转换为字节/秒
    bandwidth_bytes_per_sec = bandwidth_gbps * 1e9 / 8

    # 单次通信时间
    single_comm_time = data_size_bytes / bandwidth_bytes_per_sec

    # 总通信时间
    total_comm_time = single_comm_time * num_communications

    return total_comm_time


def calculate_computation_time(
    flops: float, num_gpus: int, gpu_tflops: float, utilization: float = 0.35
) -> float:
    """计算计算时间（秒）

    Args:
        flops: FLOPs
        num_gpus: GPU数量
        gpu_tflops: 单GPU FLOPs（单位：TFLOPS）
        utilization: GPU利用率

    Returns:
        计算时间（秒）
    """
    # 总计算能力
    total_tflops = num_gpus * gpu_tflops * utilization

    # 计算时间
    compute_time = flops / (total_tflops * 1e12)

    return compute_time


def estimate_communication_efficiency(
    parameters_billion: float,
    total_flops: float,
    num_gpus: int,
    gpu_tflops: float,
    strategy: ParallelStrategy = ParallelStrategy.DP,
    interconnect_type: InterconnectType = InterconnectType.NVLINK,
    bandwidth_gbps: Optional[float] = None,
    sequence_length: int = 2048,
    batch_size: int = 1,
    hidden_size: int = 8192,
    num_layers: int = 80,
    precision_bytes: float = 2.0,
    utilization: float = 0.35,
) -> Dict[str, Any]:
    """估算通信效率

    通信效率 = 计算时间 / (计算时间 + 通信时间)

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        total_flops: 总FLOPs
        num_gpus: GPU数量
        gpu_tflops: 单GPU FLOPs（单位：TFLOPS）
        strategy: 并行策略
        interconnect_type: 互联类型
        bandwidth_gbps: 带宽（单位：GB/s），如果为None则使用默认值
        sequence_length: 序列长度
        batch_size: 批次大小
        hidden_size: 隐藏层维度
        num_layers: 模型层数
        precision_bytes: 每个值的字节数
        utilization: GPU利用率

    Returns:
        包含通信效率估算的字典
    """
    # 获取带宽
    if bandwidth_gbps is None:
        bandwidth_map = INTERCONNECT_BANDWIDTH.get(interconnect_type, {})
        bandwidth_gbps = bandwidth_map.get("default", 900.0)

    # 计算通信数据量
    comm_data_size = get_communication_data_size(
        parameters_billion=parameters_billion,
        strategy=strategy,
        sequence_length=sequence_length,
        batch_size=batch_size,
        hidden_size=hidden_size,
        precision_bytes=precision_bytes,
    )

    # 获取通信频率乘数
    freq_multiplier = get_communication_frequency_multiplier(
        strategy=strategy, num_layers=num_layers, num_gpus=num_gpus
    )

    # 计算通信时间
    comm_time = calculate_communication_time(
        data_size_bytes=comm_data_size,
        bandwidth_gbps=bandwidth_gbps,
        num_communications=int(freq_multiplier),
    )

    # 计算计算时间
    compute_time = calculate_computation_time(
        flops=total_flops,
        num_gpus=num_gpus,
        gpu_tflops=gpu_tflops,
        utilization=utilization,
    )

    # 计算通信效率
    total_time = compute_time + comm_time
    comm_efficiency = compute_time / total_time if total_time > 0 else 0.0
    comm_overhead_ratio = comm_time / total_time if total_time > 0 else 0.0

    # 计算时间倍数（相对于理想情况）
    time_multiplier = total_time / compute_time if compute_time > 0 else 1.0

    # 计算效率损失
    efficiency_loss = (1.0 - comm_efficiency) * 100

    return {
        "communication_efficiency": comm_efficiency,
        "efficiency_loss_percentage": efficiency_loss,
        "time_multiplier": time_multiplier,
        "compute_time_seconds": compute_time,
        "communication_time_seconds": comm_time,
        "total_time_seconds": total_time,
        "communication_overhead_ratio": comm_overhead_ratio,
        "comm_data_size_bytes": comm_data_size,
        "comm_frequency_multiplier": freq_multiplier,
        "bandwidth_gbps": bandwidth_gbps,
        "parameters": {
            "parameters_billion": parameters_billion,
            "total_flops": total_flops,
            "num_gpus": num_gpus,
            "gpu_tflops": gpu_tflops,
            "strategy": strategy,
            "interconnect_type": interconnect_type,
            "num_communications": int(freq_multiplier),
        },
    }


def compare_strategy_efficiency(
    parameters_billion: float,
    total_flops: float,
    num_gpus: int,
    gpu_tflops: float,
    strategies: List[ParallelStrategy],
    interconnect_type: InterconnectType = InterconnectType.NVLINK,
    bandwidth_gbps: Optional[float] = None,
    **kwargs,
) -> Dict[str, Any]:
    """对比不同并行策略的通信效率

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        total_flops: 总FLOPs
        num_gpus: GPU数量
        gpu_tflops: 单GPU FLOPs（单位：TFLOPS）
        strategies: 并行策略列表
        interconnect_type: 互联类型
        bandwidth_gbps: 带宽（单位：GB/s）
        **kwargs: 其他传递给estimate_communication_efficiency的参数

    Returns:
        包含策略效率对比的字典
    """
    results = []

    for strategy in strategies:
        result = estimate_communication_efficiency(
            parameters_billion=parameters_billion,
            total_flops=total_flops,
            num_gpus=num_gpus,
            gpu_tflops=gpu_tflops,
            strategy=strategy,
            interconnect_type=interconnect_type,
            bandwidth_gbps=bandwidth_gbps,
            **kwargs,
        )
        results.append(result)

    # 按通信效率排序
    results.sort(key=lambda x: x["communication_efficiency"], reverse=True)

    # 计算最佳和最差策略的差距
    if results:
        best_efficiency = results[0]["communication_efficiency"]
        worst_efficiency = results[-1]["communication_efficiency"]
        efficiency_gap = best_efficiency - worst_efficiency
        time_difference = results[-1]["time_multiplier"] / results[0]["time_multiplier"]
    else:
        efficiency_gap = 0.0
        time_difference = 1.0

    return {
        "comparison_results": results,
        "best_strategy": results[0]["parameters"]["strategy"] if results else None,
        "worst_strategy": results[-1]["parameters"]["strategy"] if results else None,
        "efficiency_gap": efficiency_gap,
        "time_difference": time_difference,
        "num_strategies_compared": len(strategies),
    }


def recommend_strategy(
    parameters_billion: float,
    num_gpus: int,
    bandwidth_gbps: float,
    num_layers: int = 80,
    gpu_tflops: float = 1980.0,
) -> Dict[str, Any]:
    """推荐并行策略

    根据模型参数量、GPU数量和带宽，推荐合适的并行策略。

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        num_gpus: GPU数量
        bandwidth_gbps: 带宽（单位：GB/s）
        num_layers: 模型层数
        gpu_tflops: 单GPU FLOPs（单位：TFLOPS）

    Returns:
        包含策略推荐的字典
    """
    # 估算FLOPs
    from .flops_calculator import Precision

    flops_result = estimate_communication_efficiency(
        parameters_billion=parameters_billion,
        total_flops=6 * parameters_billion * 1e9 * 2e12,  # 简化估算
        num_gpus=num_gpus,
        gpu_tflops=gpu_tflops,
        strategy=ParallelStrategy.DP,  # 使用DP作为基准
        bandwidth_gbps=bandwidth_gbps,
    )

    # 根据参数量和带宽推荐策略
    if parameters_billion < 10:
        # 小模型（<10B）
        if bandwidth_gbps >= 600.0:  # NVLink 4.0+
            recommended = ParallelStrategy.DP
            reason = "小模型，带宽充足，推荐DP（最简单）"
        elif bandwidth_gbps >= 300.0:  # NVLink 3.0+
            recommended = ParallelStrategy.DP
            reason = "小模型，带宽较好，推荐DP"
        else:
            recommended = ParallelStrategy.DP
            reason = "小模型，即使带宽较低，DP仍可用"
    elif parameters_billion < 50:
        # 中等模型（10B-50B）
        if bandwidth_gbps >= 600.0:  # NVLink 4.0+
            if num_gpus >= 8:
                recommended = ParallelStrategy.TP
                reason = "中等模型，多GPU，带宽充足，推荐TP"
            else:
                recommended = ParallelStrategy.DP
                reason = "中等模型，GPU较少，推荐DP"
        elif bandwidth_gbps >= 300.0:  # NVLink 3.0+
            recommended = ParallelStrategy.DP
            reason = "中等模型，带宽有限，推荐DP"
        else:
            recommended = ParallelStrategy.DP
            reason = "中等模型，带宽较低，DP最合适"
    else:
        # 大模型（>50B）
        if bandwidth_gbps >= 900.0:  # NVLink 5.0
            if num_gpus >= 8:
                recommended = ParallelStrategy.HYBRID  # DP+TP
                reason = "大模型，多GPU，带宽最高，推荐混合并行（DP+TP）"
            else:
                recommended = ParallelStrategy.TP
                reason = "大模型，带宽最高，推荐TP"
        elif bandwidth_gbps >= 600.0:  # NVLink 4.0+
            recommended = ParallelStrategy.TP
            reason = "大模型，带宽充足，推荐TP"
        elif bandwidth_gbps >= 400.0:  # HCCS/MetaXLink
            recommended = ParallelStrategy.DP
            reason = "大模型，带宽有限，推荐DP"
        else:
            recommended = ParallelStrategy.DP
            reason = "大模型，带宽不足，DP是唯一可行选择，但效率较低"

    return {
        "recommended_strategy": recommended,
        "reason": reason,
        "model_parameters_billion": parameters_billion,
        "num_gpus": num_gpus,
        "bandwidth_gbps": bandwidth_gbps,
        "alternatives": [s for s in ParallelStrategy if s != recommended],
    }
