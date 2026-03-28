"""GPU推荐算法模块

基于效率、成本和可行性综合评分，推荐最优GPU配置。
"""

from typing import Dict, Any, List, Optional, Tuple
from enum import Enum


class ParallelStrategy(str, Enum):
    """并行策略"""

    DP = "dp"  # 数据并行
    TP = "tp"  # 张量并行
    PP = "pp"  # 流水线并行
    EP = "ep"  # 专家并行
    HYBRID = "hybrid"  # 混合并行


# 权重配置
WEIGHTS = {
    "efficiency": 0.6,  # 效率权重60%
    "cost": 0.4,  # 成本权重40%
}


def calculate_gpu_score(
    gpu_config: Dict[str, Any],
    training_requirements: Dict[str, Any],
    weights: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """计算GPU配置的综合评分

    公式：Fit Score = (归一化效率 × 0.6) + (归一化成本 × 0.4)
    注意：成本是反向的，成本越低，成本分数越高

    Args:
        gpu_config: GPU配置，包含：
            - gpu_id: GPU ID
            - name: GPU名称
            - vram_gb: 显存（GB）
            - tflops_fp16: FP16 TFLOPS
            - interconnect_type: 互联类型
            - interconnect_bandwidth_gbps: 互联带宽（GB/s）
            - price_usd: 价格（美元），可选
            - cloud_hourly_cost_usd: 云端每小时成本（美元），可选
        training_requirements: 训练需求，包含：
            - parameters_billion: 模型参数量（单位：十亿）
            - required_memory_gb: 需要的显存（GB）
            - parallel_strategy: 并行策略
            - num_gpus: GPU数量
        weights: 权重配置，默认为WEIGHTS

    Returns:
        包含综合评分的字典
    """
    if weights is None:
        weights = WEIGHTS

    # 1. 显存评分
    vram_score = _calculate_memory_score(
        gpu_memory_gb=gpu_config.get("vram_gb", 0),
        required_memory_gb=training_requirements.get("required_memory_gb", 0),
    )

    # 2. 计算性能评分
    compute_score = _calculate_compute_score(
        gpu_tflops=gpu_config.get("tflops_fp16", 0),
        parameters_billion=training_requirements.get("parameters_billion", 0),
    )

    # 3. 带宽评分
    bandwidth_score = _calculate_bandwidth_score(
        gpu_bandwidth=gpu_config.get("interconnect_bandwidth_gbps", 0),
        parallel_strategy=training_requirements.get(
            "parallel_strategy", ParallelStrategy.DP
        ),
    )

    # 4. 综合效率评分（归一化到0-100）
    efficiency_score = (vram_score + compute_score + bandwidth_score) / 3.0

    # 5. 成本评分
    cost_score = _calculate_cost_score(
        gpu_config=gpu_config, num_gpus=training_requirements.get("num_gpus", 1)
    )

    # 6. 综合评分
    fit_score = (efficiency_score * weights["efficiency"]) + (
        cost_score * weights["cost"]
    )

    return {
        "gpu_id": gpu_config.get("gpu_id"),
        "gpu_name": gpu_config.get("name"),
        "fit_score": fit_score,
        "breakdown": {
            "memory_score": vram_score,
            "compute_score": compute_score,
            "bandwidth_score": bandwidth_score,
            "efficiency_score": efficiency_score,
            "cost_score": cost_score,
        },
        "details": {
            "memory_feasible": vram_score > 0,
            "compute_adequate": compute_score > 50,
            "bandwidth_adequate": bandwidth_score > 50,
            "cost_reasonable": cost_score > 50,
        },
    }


def _calculate_memory_score(gpu_memory_gb: float, required_memory_gb: float) -> float:
    """计算显存评分

    规则：
    - GPU显存 >= 需求显存：100分
    - GPU显存 < 需求显存：0分（不可行）

    Args:
        gpu_memory_gb: GPU显存（GB）
        required_memory_gb: 需要的显存（GB）

    Returns:
        显存评分（0-100）
    """
    if gpu_memory_gb >= required_memory_gb:
        return 100.0
    else:
        return 0.0


def _calculate_compute_score(gpu_tflops: float, parameters_billion: float) -> float:
    """计算性能评分

    规则：
    - 基于GPU性能相对于模型需求的比值评分
    - 比值 >= 2.0：100分（性能充足）
    - 比值在0.5-2.0之间：线性评分
    - 比值 < 0.5：50分（性能不足）

    Args:
        gpu_tflops: GPU TFLOPS
        parameters_billion: 模型参数量（单位：十亿）

    Returns:
        性能评分（0-100）
    """
    # 估算需要的性能（经验值）
    if parameters_billion < 10:
        # 小模型（<10B）：至少100 TFLOPS
        required_tflops = 100.0
    elif parameters_billion < 50:
        # 中等模型（10B-50B）：至少300 TFLOPS
        required_tflops = 300.0
    else:
        # 大模型（>50B）：至少600 TFLOPS
        required_tflops = 600.0

    # 计算性能比值
    if required_tflops > 0:
        ratio = gpu_tflops / required_tflops
    else:
        ratio = float("inf")

    # 评分
    if ratio >= 2.0:
        return 100.0
    elif ratio >= 0.5:
        # 线性映射：0.5 -> 50分，2.0 -> 100分
        return 50.0 + (ratio - 0.5) * (100.0 - 50.0) / (2.0 - 0.5)
    else:
        return 50.0


def _calculate_bandwidth_score(
    gpu_bandwidth: float, parallel_strategy: ParallelStrategy
) -> float:
    """计算带宽评分

    规则：
    - NVLink 5.0 (900 GB/s)：100分
    - NVLink 4.0 (600 GB/s)：95分
    - NVLink 3.0 (300 GB/s)：85分
    - HCCS (400 GB/s)：90分
    - MetaXLink (700 GB/s)：92分
    - PCIe 5.0 (128 GB/s)：50分
    - PCIe 4.0 (64 GB/s)：30分
    - PCIe 3.0 (32 GB/s)：10分

    根据并行策略调整：
    - TP策略对带宽敏感：权重更高
    - DP策略对带宽不敏感：权重更低

    Args:
        gpu_bandwidth: GPU带宽（GB/s）
        parallel_strategy: 并行策略

    Returns:
        带宽评分（0-100）
    """
    # 基础带宽评分
    if gpu_bandwidth >= 900.0:
        base_score = 100.0
    elif gpu_bandwidth >= 700.0:
        base_score = 92.0
    elif gpu_bandwidth >= 600.0:
        base_score = 95.0
    elif gpu_bandwidth >= 400.0:
        base_score = 90.0
    elif gpu_bandwidth >= 300.0:
        base_score = 85.0
    elif gpu_bandwidth >= 128.0:
        base_score = 50.0
    elif gpu_bandwidth >= 64.0:
        base_score = 30.0
    elif gpu_bandwidth >= 32.0:
        base_score = 10.0
    else:
        base_score = 5.0

    # 根据并行策略调整
    if parallel_strategy == ParallelStrategy.TP:
        # TP对带宽最敏感
        score = base_score * 1.2
    elif parallel_strategy == ParallelStrategy.PP:
        # PP对带宽较敏感
        score = base_score * 1.1
    elif parallel_strategy == ParallelStrategy.DP:
        # DP对带宽不敏感
        score = base_score * 0.9
    else:
        score = base_score

    # 限制在0-100之间
    return min(max(score, 0.0), 100.0)


def _calculate_cost_score(gpu_config: Dict[str, Any], num_gpus: int) -> float:
    """计算成本评分

    规则：
    - 使用云端每小时成本（如果有）
    - 成本越低，评分越高
    - 假设参考成本：$1.00/GPU/小时

    Args:
        gpu_config: GPU配置
        num_gpus: GPU数量

    Returns:
        成本评分（0-100）
    """
    # 获取成本信息
    hourly_cost = gpu_config.get("cloud_hourly_cost_usd")
    if hourly_cost is None:
        # 没有成本信息，假设中等评分
        return 70.0

    # 总成本
    total_cost = hourly_cost * num_gpus

    # 参考成本（假设$1.00/GPU/小时）
    reference_cost = 1.0 * num_gpus

    # 计算成本比值
    if reference_cost > 0:
        cost_ratio = total_cost / reference_cost
    else:
        cost_ratio = 1.0

    # 评分（成本越低，评分越高）
    if cost_ratio <= 0.5:
        return 100.0
    elif cost_ratio <= 1.0:
        # 线性映射：0.5 -> 100分，1.0 -> 80分
        return 80.0 + (0.5 - cost_ratio) * (100.0 - 80.0) / (0.5 - 1.0)
    elif cost_ratio <= 2.0:
        # 线性映射：1.0 -> 80分，2.0 -> 50分
        return 50.0 + (1.0 - cost_ratio) * (80.0 - 50.0) / (1.0 - 2.0)
    elif cost_ratio <= 5.0:
        # 线性映射：2.0 -> 50分，5.0 -> 20分
        return 20.0 + (2.0 - cost_ratio) * (50.0 - 20.0) / (2.0 - 5.0)
    else:
        return 10.0


def recommend_gpu_configurations(
    gpu_options: List[Dict[str, Any]],
    training_requirements: Dict[str, Any],
    max_num_gpus: int = 64,
    gpu_count_options: Optional[List[int]] = None,
    top_n: int = 5,
    weights: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """推荐GPU配置

    对不同GPU数量和类型进行评分，推荐Top N配置。

    Args:
        gpu_options: GPU选项列表
        training_requirements: 训练需求
        max_num_gpus: 最大GPU数量
        gpu_count_options: GPU数量选项列表（如果为None，使用默认选项）
        top_n: 返回前N个推荐
        weights: 权重配置

    Returns:
        包含Top N推荐配置的字典
    """
    if gpu_count_options is None:
        gpu_count_options = [1, 2, 4, 8, 16, 32, 64]
    else:
        gpu_count_options = [n for n in gpu_count_options if n <= max_num_gpus]

    # 生成所有可能的配置
    all_configs = []

    for gpu in gpu_options:
        for num_gpus in gpu_count_options:
            # 计算评分
            config_requirements = training_requirements.copy()
            config_requirements["num_gpus"] = num_gpus

            score_result = calculate_gpu_score(
                gpu_config=gpu,
                training_requirements=config_requirements,
                weights=weights,
            )

            # 添加配置信息
            score_result["num_gpus"] = num_gpus
            score_result["total_cost"] = gpu.get("cloud_hourly_cost_usd", 0) * num_gpus

            all_configs.append(score_result)

    # 过滤不可行的配置（显存不足）
    feasible_configs = [c for c in all_configs if c["breakdown"]["memory_score"] > 0]

    # 按综合评分排序
    feasible_configs.sort(key=lambda x: x["fit_score"], reverse=True)

    # 获取Top N
    top_configs = feasible_configs[:top_n]

    return {
        "top_n_recommendations": top_configs,
        "num_total_configs": len(all_configs),
        "num_feasible_configs": len(feasible_configs),
        "num_infeasible_configs": len(all_configs) - len(feasible_configs),
        "training_requirements": training_requirements,
        "weights_used": weights or WEIGHTS,
    }


def compare_gpu_configs(
    gpu_configs: List[Dict[str, Any]], training_requirements: Dict[str, Any]
) -> Dict[str, Any]:
    """对比不同GPU配置

    Args:
        gpu_configs: GPU配置列表
        training_requirements: 训练需求

    Returns:
        包含GPU配置对比的字典
    """
    comparison_results = []

    for gpu in gpu_configs:
        # 计算评分
        score_result = calculate_gpu_score(
            gpu_config=gpu, training_requirements=training_requirements
        )

        comparison_results.append(score_result)

    # 按综合评分排序
    comparison_results.sort(key=lambda x: x["fit_score"], reverse=True)

    # 计算最佳和最差配置的差距
    if comparison_results:
        best_score = comparison_results[0]["fit_score"]
        worst_score = comparison_results[-1]["fit_score"]
        score_gap = best_score - worst_score
    else:
        score_gap = 0.0

    return {
        "comparison_results": comparison_results,
        "best_config": comparison_results[0] if comparison_results else None,
        "worst_config": comparison_results[-1] if comparison_results else None,
        "score_gap": score_gap,
        "num_configs_compared": len(gpu_configs),
    }


def estimate_optimal_num_gpus(
    gpu_tflops: float,
    total_flops: float,
    target_time_hours: float,
    utilization: float = 0.35,
    bandwidth_overhead: float = 0.0,
) -> float:
    """估算最优GPU数量

    根据目标训练时间，估算需要的GPU数量。

    公式：num_gpus = total_flops / (target_time_hours × 3600 × gpu_tflops × utilization × (1 - bandwidth_overhead)) × 10^12

    Args:
        gpu_tflops: 单GPU FLOPs（单位：TFLOPS）
        total_flops: 总FLOPs
        target_time_hours: 目标训练时间（小时）
        utilization: GPU利用率
        bandwidth_overhead: 带宽开销比例

    Returns:
        估算的最优GPU数量
    """
    import math

    if target_time_hours <= 0:
        return 0.0

    # 计算每秒需要的FLOPS
    required_flops_per_second = total_flops / (target_time_hours * 3600)

    # 计算每GPU的实际FLOPS（考虑利用率和带宽开销）
    effective_flops_per_gpu = gpu_tflops * utilization * (1 - bandwidth_overhead) * 1e12

    if effective_flops_per_gpu <= 0:
        return float("inf")

    # 计算GPU数量
    num_gpus = required_flops_per_second / effective_flops_per_gpu

    # 向上取整
    optimal_num_gpus = float(math.ceil(num_gpus))

    return optimal_num_gpus


def optimize_gpu_configuration(
    gpu_options: List[Dict[str, Any]],
    training_requirements: Dict[str, Any],
    constraints: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """优化GPU配置

    在满足约束条件的前提下，寻找最优GPU配置。

    Args:
        gpu_options: GPU选项列表
        training_requirements: 训练需求
        constraints: 约束条件，包含：
            - max_total_cost: 最大总成本
            - max_num_gpus: 最大GPU数量
            - min_efficiency: 最小效率要求

    Returns:
        包含优化结果的字典
    """
    if constraints is None:
        constraints = {}

    # 生成所有可能的配置
    all_configs = []

    for gpu in gpu_options:
        # 估算最优GPU数量
        num_gpus = estimate_optimal_num_gpus(
            gpu_tflops=gpu.get("tflops_fp16", 0),
            total_flops=training_requirements.get("total_flops", 0),
            target_time_hours=training_requirements.get("target_time_hours", 24),
            utilization=0.35,
        )

        # 应用最大GPU数量约束
        if "max_num_gpus" in constraints:
            num_gpus = min(num_gpus, constraints["max_num_gpus"])

        # 评估配置
        config_requirements = training_requirements.copy()
        config_requirements["num_gpus"] = num_gpus

        score_result = calculate_gpu_score(
            gpu_config=gpu, training_requirements=config_requirements
        )

        # 检查约束
        feasible = True

        # 成本约束
        if "max_total_cost" in constraints:
            total_cost = gpu.get("cloud_hourly_cost_usd", 0) * num_gpus
            if total_cost > constraints["max_total_cost"]:
                feasible = False

        # 效率约束
        if "min_efficiency" in constraints:
            if (
                score_result["breakdown"]["efficiency_score"]
                < constraints["min_efficiency"]
            ):
                feasible = False

        score_result["feasible"] = feasible
        score_result["num_gpus"] = num_gpus
        all_configs.append(score_result)

    # 过滤可行配置
    feasible_configs = [c for c in all_configs if c["feasible"]]

    # 如果没有可行配置，返回最佳不可行配置
    if not feasible_configs:
        best_config = None
        for config in all_configs:
            if best_config is None or config["fit_score"] > best_config["fit_score"]:
                best_config = config
        if best_config is not None:
            best_config["all_constraints_failed"] = True
        return {
            "optimal_config": best_config,
            "num_feasible_configs": 0,
            "all_constraints_failed": True,
            "reason": "没有配置满足所有约束条件",
        }

    # 找到最优可行配置
    optimal_config = None
    for config in feasible_configs:
        if optimal_config is None or config["fit_score"] > optimal_config["fit_score"]:
            optimal_config = config

    return {
        "optimal_config": optimal_config,
        "num_feasible_configs": len(feasible_configs),
        "all_constraints_failed": False,
    }
