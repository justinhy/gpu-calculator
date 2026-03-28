"""卡间带宽检查算法模块

评估GPU互联带宽对训练效率的影响。
"""

from typing import Dict, Any, Optional, List, Union
from core.types import BandwidthLevel, InterconnectType, ParallelStrategy
from core.constants import (
    BANDWIDTH_THRESHOLDS,
    BANDWIDTH_EFFICIENCY_SCORE,
    STRATEGY_BANDWIDTH_SENSITIVITY,
    INTERCONNECT_TO_LEVEL,
)


def get_bandwidth_level(
    interconnect_type_or_bandwidth: Union[str, float],
    bandwidth_gbps: Optional[float] = None,
) -> BandwidthLevel:
    """获取带宽等级

    支持两种调用方式：
    1. get_bandwidth_level(interconnect_type, bandwidth_gbps) - 新版，推荐
    2. get_bandwidth_level(bandwidth_gbps) - 旧版，向后兼容

    Args:
        interconnect_type_or_bandwidth: 互联类型（字符串）或带宽值（数值）
        bandwidth_gbps: 带宽（单位：GB/s），当第一个参数是互联类型时必需

    Returns:
        带宽等级

    Examples:
        >>> # 新版调用（推荐）
        >>> get_bandwidth_level("nvlink", 900.0)
        >>> # 旧版调用（向后兼容）
        >>> get_bandwidth_level(900.0)
    """
    # 向后兼容：如果只传一个参数且是数值，则自动推断互联类型
    if bandwidth_gbps is None and isinstance(interconnect_type_or_bandwidth, (int, float)):
        bandwidth_gbps = interconnect_type_or_bandwidth
        # 根据带宽自动推断互联类型
        if bandwidth_gbps >= 900:
            interconnect_type = "nvlink"
        elif bandwidth_gbps >= 700:
            interconnect_type = "metaxlink"
        elif bandwidth_gbps >= 600:
            interconnect_type = "nvlink"
        elif bandwidth_gbps >= 400:
            interconnect_type = "hccs"
        elif bandwidth_gbps >= 128:
            interconnect_type = "pcie"
        else:
            interconnect_type = "pcie"
    else:
        interconnect_type = interconnect_type_or_bandwidth
        bandwidth_gbps = bandwidth_gbps  # type: ignore

    # 使用core模块中的函数
    from core.types import get_bandwidth_level_by_bandwidth

    return get_bandwidth_level_by_bandwidth(interconnect_type, bandwidth_gbps)  # type: ignore


def calculate_communication_overhead_ratio(
    bandwidth_level: BandwidthLevel,
    parallel_strategy: ParallelStrategy = ParallelStrategy.TP,
    num_gpus: int = 8,
    model_parameters_billion: float = 70.0,
    sequence_length: int = 2048,
    batch_size: int = 1,
) -> float:
    """计算通信开销比例

    通信开销比例 = 通信时间 / (计算时间 + 通信时间）

    Args:
        bandwidth_level: 带宽等级
        parallel_strategy: 并行策略
        num_gpus: GPU数量
        model_parameters_billion: 模型参数量（单位：十亿）
        sequence_length: 序列长度
        batch_size: 批次大小

    Returns:
        通信开销比例（0-1）
    """
    # 获取带宽效率评分
    efficiency_score = BANDWIDTH_EFFICIENCY_SCORE.get(bandwidth_level, 50.0)

    # 获取策略敏感度
    sensitivity = STRATEGY_BANDWIDTH_SENSITIVITY.get(parallel_strategy, 1.0)

    # 基础通信开销（基于带宽效率）
    base_overhead = 1.0 - (efficiency_score / 100.0)

    # 考虑策略敏感度
    strategy_overhead = base_overhead * sensitivity

    # 考虑GPU数量（GPU越多，通信越频繁）
    # 假设通信开销与log(num_gpus)成正比
    gpu_factor = 0.1 * (num_gpus / 8.0)

    # 总通信开销
    total_overhead = min(strategy_overhead * (1 + gpu_factor), 0.8)  # 上限80%

    return total_overhead


def estimate_training_efficiency(
    bandwidth_level: BandwidthLevel,
    parallel_strategy: ParallelStrategy = ParallelStrategy.TP,
    num_gpus: int = 8,
    num_layers: int = 80,
) -> Dict[str, Any]:
    """估算训练效率

    训练效率 = 计算时间 / (计算时间 + 通信时间) = 1 / (1 + 通信开销比例）

    Args:
        bandwidth_level: 带宽等级
        parallel_strategy: 并行策略
        num_gpus: GPU数量
        num_layers: 模型层数

    Returns:
        包含训练效率估算的字典
    """
    # 计算通信开销
    comm_overhead_ratio = calculate_communication_overhead_ratio(
        bandwidth_level=bandwidth_level,
        parallel_strategy=parallel_strategy,
        num_gpus=num_gpus,
    )

    # 计算训练效率
    training_efficiency = 1.0 / (1.0 + comm_overhead_ratio)

    # 计算效率损失
    efficiency_loss = (1.0 - training_efficiency) * 100

    # 计算训练时间倍数（相对于理想情况）
    time_multiplier = 1.0 / training_efficiency

    return {
        "training_efficiency": training_efficiency,
        "efficiency_loss_percentage": efficiency_loss,
        "time_multiplier": time_multiplier,
        "communication_overhead_ratio": comm_overhead_ratio,
        "bandwidth_level": bandwidth_level,
        "parallel_strategy": parallel_strategy,
        "num_gpus": num_gpus,
    }


def check_bandwidth_feasibility(
    interconnect_type: str,
    bandwidth_gbps: float,
    parallel_strategy: ParallelStrategy = ParallelStrategy.TP,
    num_gpus: int = 8,
    model_parameters_billion: float = 70.0,
    efficiency_threshold: float = 0.5,
) -> Dict[str, Any]:
    """检查带宽可行性

    判断GPU配置是否满足训练需求。

    Args:
        interconnect_type: 互联类型
        bandwidth_gbps: 带宽（单位：GB/s）
        parallel_strategy: 并行策略
        num_gpus: GPU数量
        model_parameters_billion: 模型参数量（单位：十亿）
        efficiency_threshold: 效率阈值（默认50%）

    Returns:
        包含可行性检查结果的字典
    """
    # 获取带宽等级
    bandwidth_level = get_bandwidth_level(interconnect_type, bandwidth_gbps)

    # 估算训练效率
    efficiency_result = estimate_training_efficiency(
        bandwidth_level=bandwidth_level,
        parallel_strategy=parallel_strategy,
        num_gpus=num_gpus,
    )

    # 判断可行性
    training_efficiency = efficiency_result["training_efficiency"]
    feasible = training_efficiency >= efficiency_threshold

    # 生成建议
    if feasible:
        if training_efficiency >= 0.9:
            recommendation = "带宽充足，训练效率优秀"
        elif training_efficiency >= 0.7:
            recommendation = "带宽良好，可以满足训练需求"
        else:
            recommendation = "带宽勉强满足需求，建议优化并行策略"
    else:
        recommendation = "带宽不足，会严重影响训练效率。建议：1）使用更高带宽的GPU；2）减少GPU数量；3）改用对带宽不敏感的并行策略"

    # 计算相对于最高带宽（L1）的性能损失
    best_efficiency = BANDWIDTH_EFFICIENCY_SCORE[BandwidthLevel.L1] / 100.0
    relative_performance = training_efficiency / best_efficiency

    return {
        "feasible": feasible,
        "training_efficiency": training_efficiency,
        "efficiency_threshold": efficiency_threshold,
        "bandwidth_level": bandwidth_level,
        "bandwidth_gbps": bandwidth_gbps,
        "interconnect_type": interconnect_type,
        "parallel_strategy": parallel_strategy,
        "time_multiplier": efficiency_result["time_multiplier"],
        "recommendation": recommendation,
        "relative_performance_percentage": relative_performance * 100,
        "efficiency_details": efficiency_result,
    }


def compare_bandwidth_efficiency(
    gpu_configs: List[Dict[str, Any]],
    parallel_strategies: List[ParallelStrategy],
    num_gpus: int = 8,
) -> Dict[str, Any]:
    """对比不同GPU配置的带宽效率

    Args:
        gpu_configs: GPU配置列表，每个包含：
            - name: GPU名称
            - interconnect_type: 互联类型
            - bandwidth_gbps: 带宽（单位：GB/s）
        parallel_strategies: 并行策略列表
        num_gpus: GPU数量

    Returns:
        包含带宽效率对比结果的字典
    """
    results = []

    for gpu in gpu_configs:
        for strategy in parallel_strategies:
            # 检查可行性
            feasibility = check_bandwidth_feasibility(
                interconnect_type=gpu["interconnect_type"],
                bandwidth_gbps=gpu["bandwidth_gbps"],
                parallel_strategy=strategy,
                num_gpus=num_gpus,
            )

            results.append(
                {
                    "gpu_name": gpu["name"],
                    "interconnect_type": gpu["interconnect_type"],
                    "bandwidth_gbps": gpu["bandwidth_gbps"],
                    "parallel_strategy": strategy,
                    "feasible": feasibility["feasible"],
                    "training_efficiency": feasibility["training_efficiency"],
                    "time_multiplier": feasibility["time_multiplier"],
                    "recommendation": feasibility["recommendation"],
                }
            )

    # 按训练效率排序
    results.sort(key=lambda x: x["training_efficiency"], reverse=True)

    # 计算最佳和最差配置的效率差距
    if results:
        best_efficiency = results[0]["training_efficiency"]
        worst_efficiency = results[-1]["training_efficiency"]
        efficiency_gap = best_efficiency - worst_efficiency
        time_difference = results[-1]["time_multiplier"] / results[0]["time_multiplier"]
    else:
        efficiency_gap = 0.0
        time_difference = 1.0

    return {
        "comparison_results": results,
        "best_config": results[0] if results else None,
        "worst_config": results[-1] if results else None,
        "efficiency_gap": efficiency_gap,
        "time_difference": time_difference,
        "num_gpus": num_gpus,
    }


def get_bandwidth_recommendation(
    model_parameters_billion: float,
    parallel_strategy: ParallelStrategy = ParallelStrategy.TP,
    target_efficiency: float = 0.8,
) -> Dict[str, Any]:
    """获取带宽推荐

    根据模型参数和并行策略，推荐合适的带宽等级。

    Args:
        model_parameters_billion: 模型参数量（单位：十亿）
        parallel_strategy: 并行策略
        target_efficiency: 目标效率

    Returns:
        包含带宽推荐的字典
    """
    # 计算需要的带宽等级
    # 模型越大，对带宽要求越高
    if model_parameters_billion < 10:
        # 小模型（<10B）
        required_level = BandwidthLevel.L3  # NVLink 3.0 (300 GB/s)
    elif model_parameters_billion < 50:
        # 中等模型（10B-50B）
        required_level = BandwidthLevel.L2  # NVLink 4.0 (600 GB/s)
    else:
        # 大模型（>50B）
        required_level = BandwidthLevel.L1  # NVLink 5.0 (900 GB/s)

    # 根据并行策略调整
    sensitivity = STRATEGY_BANDWIDTH_SENSITIVITY.get(parallel_strategy, 1.0)
    if sensitivity > 2.0:
        # 高敏感策略（如TP），需要更高带宽
        level_order = [
            BandwidthLevel.L1,
            BandwidthLevel.L2,
            BandwidthLevel.L3,
            BandwidthLevel.L5,
            BandwidthLevel.L4,
            BandwidthLevel.L6,
        ]
        current_index = level_order.index(required_level)
        if current_index > 0:
            required_level = level_order[current_index - 1]

    # 获取推荐的带宽值
    recommended_bandwidth = BANDWIDTH_THRESHOLDS.get(required_level, 900.0)

    # 列出满足要求的GPU类型
    if required_level == BandwidthLevel.L1:
        recommended_gpu_types = ["NVIDIA H100/H200", "NVIDIA A100 (NVLink 3.0)"]
    elif required_level == BandwidthLevel.L2:
        recommended_gpu_types = ["NVIDIA A100", "NVIDIA H100/H200"]
    elif required_level == BandwidthLevel.L3:
        recommended_gpu_types = ["NVIDIA A100"]
    elif required_level == BandwidthLevel.L4:
        recommended_gpu_types = ["华为昇腾910B3"]
    elif required_level == BandwidthLevel.L5:
        recommended_gpu_types = ["沐曦曦云C500"]
    else:
        recommended_gpu_types = ["消费级GPU（RTX系列）", "天数智芯天垓150"]

    return {
        "required_bandwidth_level": required_level,
        "required_bandwidth_gbps": recommended_bandwidth,
        "recommended_gpu_types": recommended_gpu_types,
        "parallel_strategy": parallel_strategy,
        "model_parameters_billion": model_parameters_billion,
        "reason": f"模型参数量{model_parameters_billion}B，{parallel_strategy}策略对带宽敏感度{sensitivity}，推荐{required_level}等级",
    }
