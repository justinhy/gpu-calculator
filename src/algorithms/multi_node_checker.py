"""多机互联检查算法模块

评估跨节点网络带宽对训练效率的影响。
"""

from typing import Dict, Any, Optional, List
from enum import Enum


class NetworkType(str, Enum):
    """网络类型"""

    INFINIBAND = "infiniband"
    ETHERNET = "ethernet"
    UNKNOWN = "unknown"


class InfiniBandGeneration(str, Enum):
    """InfiniBand代际"""

    HDR = "hdr"  # HDR (HDR100/200 Gb/s)
    EDR = "edr"  # EDR (100 Gb/s)
    FDR = "fdr"  # FDR (56 Gb/s)
    QDR = "qdr"  # QDR (40 Gb/s)


class EthernetSpeed(str, Enum):
    """以太网速度"""

    _100GBE = "100gbe"  # 100 Gb/s
    _40GBE = "40gbe"  # 40 Gb/s
    _25GBE = "25gbe"  # 25 Gb/s
    _10GBE = "10gbe"  # 10 Gb/s


# 网络带宽（单位：GB/s）
NETWORK_BANDWIDTH = {
    NetworkType.INFINIBAND: {
        InfiniBandGeneration.HDR: 200.0,  # HDR100/200 Gb/s = 25 GB/s
        InfiniBandGeneration.EDR: 100.0,  # EDR 100 Gb/s = 12.5 GB/s
        InfiniBandGeneration.FDR: 56.0,  # FDR 56 Gb/s = 7 GB/s
        InfiniBandGeneration.QDR: 40.0,  # QDR 40 Gb/s = 5 GB/s
        "default": 100.0,
    },
    NetworkType.ETHERNET: {
        EthernetSpeed._100GBE: 12.5,  # 100 Gb/s = 12.5 GB/s
        EthernetSpeed._40GBE: 5.0,  # 40 Gb/s = 5 GB/s
        EthernetSpeed._25GBE: 3.125,  # 25 Gb/s = 3.125 GB/s
        EthernetSpeed._10GBE: 1.25,  # 10 Gb/s = 1.25 GB/s
        "default": 5.0,
    },
}


# 网络类型对应的评分（0-100）
NETWORK_SCORE = {
    NetworkType.INFINIBAND: {
        InfiniBandGeneration.HDR: 100.0,
        InfiniBandGeneration.EDR: 85.0,
        InfiniBandGeneration.FDR: 70.0,
        InfiniBandGeneration.QDR: 55.0,
    },
    NetworkType.ETHERNET: {
        EthernetSpeed._100GBE: 80.0,
        EthernetSpeed._40GBE: 60.0,
        EthernetSpeed._25GBE: 45.0,
        EthernetSpeed._10GBE: 30.0,
    },
}


# 拓扑结构
class TopologyType(str, Enum):
    """拓扑类型"""

    TORUS = "torus"  # 环面体
    MESH = "mesh"  # 网格
    FAT_TREE = "fat_tree"  # 胖树
    DRAGONFLY = "dragonfly"  # 蜻蜓


def get_network_bandwidth(
    network_type: NetworkType, generation: Optional[str] = None
) -> float:
    """获取网络带宽

    Args:
        network_type: 网络类型
        generation: 代际（如InfiniBand的HDR/EDR，或以太网的40gbe/10gbe）

    Returns:
        网络带宽（单位：GB/s）
    """
    network_map = NETWORK_BANDWIDTH.get(network_type, {})

    if generation:
        # 使用指定的代际
        return network_map.get(generation, network_map.get("default", 100.0))
    else:
        # 使用默认值
        return network_map.get("default", 100.0)


def calculate_cross_node_communication(
    parameters_billion: float,
    num_nodes: int,
    num_gpus_per_node: int,
    parallel_strategy: str = "dp",
    batch_size: int = 1,
    precision_bytes: float = 2.0,
) -> float:
    """计算跨节点通信数据量

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        num_nodes: 节点数量
        num_gpus_per_node: 每节点GPU数量
        parallel_strategy: 并行策略（dp/tp/pp）
        batch_size: 批次大小
        precision_bytes: 每个值的字节数

    Returns:
        跨节点通信数据量（字节）
    """
    # 总GPU数量
    total_gpus = num_nodes * num_gpus_per_node

    # 基础通信数据量（基于参数量）
    parameters = parameters_billion * 1e9

    # 根据并行策略调整
    if parallel_strategy == "dp":
        # 数据并行：主要进行梯度聚合
        # 跨节点通信约占总通信的 (num_nodes-1) / num_nodes
        comm_ratio = (num_nodes - 1) / num_nodes
        comm_data = parameters * 0.1 * comm_ratio
    elif parallel_strategy == "tp":
        # 张量并行：每层都有跨节点通信
        # 假设80层
        comm_data = parameters * 0.2 * 80 * ((num_nodes - 1) / num_nodes)
    elif parallel_strategy == "pp":
        # 流水线并行：每层有跨节点通信
        comm_data = parameters * 0.15 * 80 * ((num_nodes - 1) / num_nodes)
    else:
        # 其他策略
        comm_ratio = (num_nodes - 1) / num_nodes
        comm_data = parameters * 0.1 * comm_ratio

    return comm_data


def calculate_cross_node_communication_time(
    comm_data_bytes: float,
    network_bandwidth_gbps: float,
    num_nodes: int,
    topology: TopologyType = TopologyType.FAT_TREE,
) -> float:
    """计算跨节点通信时间（秒）

    Args:
        comm_data_bytes: 通信数据量（字节）
        network_bandwidth_gbps: 网络带宽（单位：GB/s）
        num_nodes: 节点数量
        topology: 网络拓扑

    Returns:
        通信时间（秒）
    """
    # 带宽转换为字节/秒
    bandwidth_bytes_per_sec = network_bandwidth_gbps * 1e9 / 8

    # 基础通信时间
    base_comm_time = comm_data_bytes / bandwidth_bytes_per_sec

    # 根据拓扑调整
    if topology == TopologyType.FAT_TREE:
        # 胖树：通信效率高，无需额外开销
        topology_factor = 1.0
    elif topology == TopologyType.MESH:
        # 网格：通信距离影响
        avg_hops = num_nodes**0.5  # 假设2D网格
        topology_factor = avg_hops
    elif topology == TopologyType.TORUS:
        # 环面体：通信距离较小
        avg_hops = num_nodes**0.5 / 2
        topology_factor = avg_hops
    elif topology == TopologyType.DRAGONFLY:
        # 蜻蜓：最优拓扑
        topology_factor = 1.2  # 轻微开销
    else:
        topology_factor = 1.5  # 默认开销

    # 总通信时间
    total_comm_time = base_comm_time * topology_factor

    return total_comm_time


def estimate_network_efficiency(
    parameters_billion: float,
    total_flops: float,
    num_nodes: int,
    num_gpus_per_node: int,
    network_type: NetworkType = NetworkType.INFINIBAND,
    network_generation: Optional[str] = None,
    parallel_strategy: str = "dp",
    topology: TopologyType = TopologyType.FAT_TREE,
    gpu_tflops: float = 1980.0,
    utilization: float = 0.35,
) -> Dict[str, Any]:
    """估算网络效率

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        total_flops: 总FLOPs
        num_nodes: 节点数量
        num_gpus_per_node: 每节点GPU数量
        network_type: 网络类型
        network_generation: 网络代际
        parallel_strategy: 并行策略
        topology: 网络拓扑
        gpu_tflops: 单GPU FLOPs（单位：TFLOPS）
        utilization: GPU利用率

    Returns:
        包含网络效率估算的字典
    """
    # 获取网络带宽
    network_bandwidth = get_network_bandwidth(network_type, network_generation)

    # 计算跨节点通信数据量
    comm_data = calculate_cross_node_communication(
        parameters_billion=parameters_billion,
        num_nodes=num_nodes,
        num_gpus_per_node=num_gpus_per_node,
        parallel_strategy=parallel_strategy,
    )

    # 计算跨节点通信时间
    comm_time = calculate_cross_node_communication_time(
        comm_data_bytes=comm_data,
        network_bandwidth_gbps=network_bandwidth,
        num_nodes=num_nodes,
        topology=topology,
    )

    # 计算计算时间
    total_gpus = num_nodes * num_gpus_per_node
    compute_time = total_flops / (total_gpus * gpu_tflops * 1e12 * utilization)

    # 计算网络效率
    total_time = compute_time + comm_time
    network_efficiency = compute_time / total_time if total_time > 0 else 0.0
    network_overhead_ratio = comm_time / total_time if total_time > 0 else 0.0

    # 计算时间倍数
    time_multiplier = total_time / compute_time if compute_time > 0 else 1.0

    return {
        "network_efficiency": network_efficiency,
        "efficiency_loss_percentage": (1.0 - network_efficiency) * 100,
        "time_multiplier": time_multiplier,
        "compute_time_seconds": compute_time,
        "network_communication_time_seconds": comm_time,
        "total_time_seconds": total_time,
        "network_overhead_ratio": network_overhead_ratio,
        "network_bandwidth_gbps": network_bandwidth,
        "network_type": network_type,
        "topology": topology,
        "parameters": {
            "parameters_billion": parameters_billion,
            "total_flops": total_flops,
            "num_nodes": num_nodes,
            "num_gpus_per_node": num_gpus_per_node,
            "parallel_strategy": parallel_strategy,
        },
    }


def check_network_feasibility(
    parameters_billion: float,
    total_flops: float,
    num_nodes: int,
    num_gpus_per_node: int,
    network_type: NetworkType = NetworkType.INFINIBAND,
    network_generation: Optional[str] = None,
    parallel_strategy: str = "dp",
    efficiency_threshold: float = 0.5,
) -> Dict[str, Any]:
    """检查网络可行性

    判断网络配置是否满足训练需求。

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        total_flops: 总FLOPs
        num_nodes: 节点数量
        num_gpus_per_node: 每节点GPU数量
        network_type: 网络类型
        network_generation: 网络代际
        parallel_strategy: 并行策略
        efficiency_threshold: 效率阈值（默认50%）

    Returns:
        包含可行性检查结果的字典
    """
    # 估算网络效率
    efficiency_result = estimate_network_efficiency(
        parameters_billion=parameters_billion,
        total_flops=total_flops,
        num_nodes=num_nodes,
        num_gpus_per_node=num_gpus_per_node,
        network_type=network_type,
        network_generation=network_generation,
        parallel_strategy=parallel_strategy,
    )

    # 判断可行性
    network_efficiency = efficiency_result["network_efficiency"]
    feasible = network_efficiency >= efficiency_threshold

    # 生成建议
    if feasible:
        if network_efficiency >= 0.9:
            recommendation = "网络带宽充足，跨节点通信效率优秀"
        elif network_efficiency >= 0.7:
            recommendation = "网络带宽良好，可以满足跨节点训练需求"
        else:
            recommendation = "网络带宽勉强满足需求，建议优化并行策略或减少节点数量"
    else:
        if network_type == NetworkType.ETHERNET:
            recommendation = (
                "以太网带宽不足，会严重影响训练效率。建议升级到InfiniBand (HDR/EDR)"
            )
        else:
            recommendation = f"网络带宽不足，会严重影响训练效率。建议：1）使用更高带宽的网络（如InfiniBand HDR）；2）减少节点数量；3）改用对网络不敏感的并行策略"

    # 计算相对于最优网络（InfiniBand HDR）的性能损失
    best_efficiency = (
        NETWORK_SCORE[NetworkType.INFINIBAND][InfiniBandGeneration.HDR] / 100.0
    )
    relative_performance = network_efficiency / best_efficiency

    return {
        "feasible": feasible,
        "network_efficiency": network_efficiency,
        "efficiency_threshold": efficiency_threshold,
        "network_type": network_type,
        "network_generation": network_generation,
        "num_nodes": num_nodes,
        "time_multiplier": efficiency_result["time_multiplier"],
        "recommendation": recommendation,
        "relative_performance_percentage": relative_performance * 100,
        "efficiency_details": efficiency_result,
    }


def compare_network_configurations(
    parameters_billion: float,
    total_flops: float,
    num_nodes: int,
    num_gpus_per_node: int,
    network_configs: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """对比不同网络配置

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        total_flops: 总FLOPs
        num_nodes: 节点数量
        num_gpus_per_node: 每节点GPU数量
        network_configs: 网络配置列表，每个包含：
            - network_type: 网络类型
            - generation: 网络代际（可选）

    Returns:
        包含网络配置对比的字典
    """
    results = []

    for config in network_configs:
        # 检查可行性
        feasibility = check_network_feasibility(
            parameters_billion=parameters_billion,
            total_flops=total_flops,
            num_nodes=num_nodes,
            num_gpus_per_node=num_gpus_per_node,
            network_type=config.get("network_type", NetworkType.INFINIBAND),
            network_generation=config.get("generation"),
        )

        results.append(
            {
                "network_type": config.get("network_type"),
                "generation": config.get("generation"),
                "feasible": feasibility["feasible"],
                "network_efficiency": feasibility["network_efficiency"],
                "time_multiplier": feasibility["time_multiplier"],
                "recommendation": feasibility["recommendation"],
            }
        )

    # 按网络效率排序
    results.sort(key=lambda x: x["network_efficiency"], reverse=True)

    # 计算最佳和最差配置的差距
    if results:
        best_efficiency = results[0]["network_efficiency"]
        worst_efficiency = results[-1]["network_efficiency"]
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
        "num_configs_compared": len(network_configs),
    }


def recommend_network_configuration(
    parameters_billion: float, num_nodes: int, parallel_strategy: str = "dp"
) -> Dict[str, Any]:
    """推荐网络配置

    根据模型参数量和节点数量，推荐合适的网络配置。

    Args:
        parameters_billion: 模型参数量（单位：十亿）
        num_nodes: 节点数量
        parallel_strategy: 并行策略

    Returns:
        包含网络配置推荐的字典
    """
    # 计算需要的网络带宽
    # 假设每节点需要传输的通信数据量
    parameters = parameters_billion * 1e9

    if parallel_strategy == "dp":
        # DP: 梯度聚合，通信量较小
        required_bandwidth_per_node = parameters * 0.1 / num_nodes  # GB
    elif parallel_strategy == "tp":
        # TP: 每层同步，通信量较大
        required_bandwidth_per_node = parameters * 0.2 * 80 / num_nodes  # GB
    else:
        # 其他策略
        required_bandwidth_per_node = parameters * 0.15 * 80 / num_nodes  # GB

    # 估算每秒需要传输的数据（假设100 Hz同步频率）
    required_bandwidth_gbps = (
        required_bandwidth_per_node * 100 * 8 / 1e9
    )  # GB/s -> Gb/s

    # 推荐网络配置
    if required_bandwidth_gbps <= 100.0:
        # 带宽需求 <= 100 Gb/s，推荐InfiniBand EDR
        recommended_network = {
            "type": NetworkType.INFINIBAND,
            "generation": InfiniBandGeneration.EDR,
            "bandwidth_gbps": 100.0,
            "score": 85.0,
        }
        reason = (
            f"带宽需求{required_bandwidth_gbps:.1f} Gb/s，InfiniBand EDR (100 Gb/s)充足"
        )
    elif required_bandwidth_gbps <= 200.0:
        # 带宽需求 <= 200 Gb/s，推荐InfiniBand HDR
        recommended_network = {
            "type": NetworkType.INFINIBAND,
            "generation": InfiniBandGeneration.HDR,
            "bandwidth_gbps": 200.0,
            "score": 100.0,
        }
        reason = (
            f"带宽需求{required_bandwidth_gbps:.1f} Gb/s，推荐InfiniBand HDR (200 Gb/s)"
        )
    else:
        # 带宽需求 > 200 Gb/s，需要HDR或更高
        recommended_network = {
            "type": NetworkType.INFINIBAND,
            "generation": InfiniBandGeneration.HDR,
            "bandwidth_gbps": 200.0,
            "score": 100.0,
        }
        reason = f"带宽需求{required_bandwidth_gbps:.1f} Gb/s，InfiniBand HDR (200 Gb/s)仍可能不足，建议减少节点数量"

    return {
        "required_bandwidth_gbps": required_bandwidth_gbps,
        "recommended_network": recommended_network,
        "reason": reason,
        "parameters": {
            "parameters_billion": parameters_billion,
            "num_nodes": num_nodes,
            "parallel_strategy": parallel_strategy,
        },
    }
