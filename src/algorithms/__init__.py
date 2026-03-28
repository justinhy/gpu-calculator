"""GPU计算工具 - 核心算法模块

提供FLOPs计算、显存估算、训练时间预测、带宽检查等功能。
"""

from .flops_calculator import (
    calculate_flops_transformer,
    calculate_flops_general,
    calculate_flops_for_model,
    estimate_training_tokens,
    calculate_llama70b_flops,
    calculate_llama7b_flops,
    ModelType as FLOPsModelType,
    Precision as FLOPsPrecision,
)

from .memory_calculator import (
    calculate_parameter_memory,
    calculate_gradient_memory,
    calculate_optimizer_memory,
    calculate_activation_memory,
    calculate_total_memory,
    estimate_max_batch_size,
    check_memory_feasibility,
    OptimizerType as MemoryOptimizerType,
    Precision as MemoryPrecision,
    MemoryOptimization,
)

from .training_time_calculator import (
    calculate_training_time,
    estimate_llm_training_time,
    estimate_parallel_training_time,
    ModelType as TrainingTimeModelType,
    ParallelStrategy as TrainingTimeParallelStrategy,
    Precision as TrainingTimePrecision,
)

from .bandwidth_checker import (
    get_bandwidth_level,
    calculate_communication_overhead_ratio,
    estimate_training_efficiency,
    check_bandwidth_feasibility,
    compare_bandwidth_efficiency,
    get_bandwidth_recommendation,
    BandwidthLevel,
    InterconnectType as BandwidthInterconnectType,
    ParallelStrategy as BandwidthParallelStrategy,
)

from .communication_efficiency import (
    get_communication_frequency_multiplier,
    get_communication_data_size,
    calculate_communication_time,
    calculate_computation_time,
    estimate_communication_efficiency,
    compare_strategy_efficiency,
    recommend_strategy,
    ParallelStrategy as CommParallelStrategy,
    InterconnectType as CommInterconnectType,
)

from .gpu_recommendation import (
    calculate_gpu_score,
    recommend_gpu_configurations,
    compare_gpu_configs,
    estimate_optimal_num_gpus,
    optimize_gpu_configuration,
    ParallelStrategy as RecomParallelStrategy,
)

from .multi_node_checker import (
    get_network_bandwidth,
    calculate_cross_node_communication,
    calculate_cross_node_communication_time,
    estimate_network_efficiency,
    check_network_feasibility,
    compare_network_configurations,
    recommend_network_configuration,
    NetworkType,
    InfiniBandGeneration,
    EthernetSpeed,
    TopologyType,
)

__all__ = [
    # FLOPs计算
    "calculate_flops_transformer",
    "calculate_flops_general",
    "calculate_flops_for_model",
    "estimate_training_tokens",
    "calculate_llama70b_flops",
    "calculate_llama7b_flops",
    # 显存估算
    "calculate_parameter_memory",
    "calculate_gradient_memory",
    "calculate_optimizer_memory",
    "calculate_activation_memory",
    "calculate_total_memory",
    "estimate_max_batch_size",
    "check_memory_feasibility",
    # 训练时间估算
    "calculate_training_time",
    "estimate_llm_training_time",
    "estimate_parallel_training_time",
    # 带宽检查
    "get_bandwidth_level",
    "calculate_communication_overhead_ratio",
    "estimate_training_efficiency",
    "check_bandwidth_feasibility",
    "compare_bandwidth_efficiency",
    "get_bandwidth_recommendation",
    # 通信效率
    "get_communication_frequency_multiplier",
    "get_communication_data_size",
    "calculate_communication_time",
    "calculate_computation_time",
    "estimate_communication_efficiency",
    "compare_strategy_efficiency",
    "recommend_strategy",
    # GPU推荐
    "calculate_gpu_score",
    "recommend_gpu_configurations",
    "compare_gpu_configs",
    "estimate_optimal_num_gpus",
    "optimize_gpu_configuration",
    # 多机互联
    "get_network_bandwidth",
    "calculate_cross_node_communication",
    "calculate_cross_node_communication_time",
    "estimate_network_efficiency",
    "check_network_feasibility",
    "compare_network_configurations",
    "recommend_network_configuration",
]
