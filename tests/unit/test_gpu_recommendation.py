"""GPU推荐和多机互联算法单元测试

测试GPU配置推荐、对比和多机互联网络评估。
"""

import pytest
from src.algorithms.gpu_recommendation import (
    calculate_gpu_score,
    recommend_gpu_configurations,
    compare_gpu_configs,
    estimate_optimal_num_gpus,
    optimize_gpu_configuration,
    ParallelStrategy,
)

from src.algorithms.multi_node_checker import (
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


class TestGPUScore:
    """测试GPU评分"""

    def test_score_h100_nvlink(self):
        """测试H100 + NVLink的评分"""
        score = calculate_gpu_score(
            efficiency=0.95,
            cost_per_hour=3.0,
            efficiency_weight=0.6,
            cost_weight=0.4,
        )

        # 高效率低成本，分数应该很高
        assert 0.8 <= score <= 1.0

    def test_score_rtx4090_pcie(self):
        """测试RTX 4090 + PCIe的评分"""
        score = calculate_gpu_score(
            efficiency=0.7,
            cost_per_hour=1.5,
            efficiency_weight=0.6,
            cost_weight=0.4,
        )

        # 效率中等成本低，分数应该中等
        assert 0.5 <= score < 0.8

    def test_score_weights_effect(self):
        """测试权重对评分的影响"""
        base_params = {"efficiency": 0.9, "cost_per_hour": 3.0}

        score_efficiency = calculate_gpu_score(
            **base_params, efficiency_weight=0.8, cost_weight=0.2
        )
        score_cost = calculate_gpu_score(
            **base_params, efficiency_weight=0.2, cost_weight=0.8
        )

        # 效率权重高时分数应该更高
        assert score_efficiency > score_cost


class TestGPURecommendation:
    """测试GPU配置推荐"""

    def test_recommend_gpu_configs(self):
        """测试GPU配置推荐"""
        gpu_specs = [
            {
                "gpu_id": "h100_80g",
                "name": "NVIDIA H100 80GB",
                "fp16_tflops": 1980.0,
                "interconnect_bandwidth_gbps": 900.0,
                "vram_gb": 80.0,
                "cost_per_hour": 3.0,
            },
            {
                "gpu_id": "a100_80g",
                "name": "NVIDIA A100 80GB",
                "fp16_tflops": 624.0,
                "interconnect_bandwidth_gbps": 600.0,
                "vram_gb": 80.0,
                "cost_per_hour": 3.5,
            },
            {
                "gpu_id": "rtx4090_24g",
                "name": "NVIDIA RTX 4090 24GB",
                "fp16_tflops": 330.2,
                "interconnect_bandwidth_gbps": 64.0,
                "vram_gb": 24.0,
                "cost_per_hour": 1.5,
            },
        ]

        result = recommend_gpu_configurations(
            gpu_specs=gpu_specs,
            model_parameters_billion=70.0,
            total_flops=8.4e23,
            parallel_strategy=ParallelStrategy.TP,
            max_cost_per_hour=10.0,
            top_n=3,
        )

        # 验证结果结构
        assert "recommendations" in result
        assert len(result["recommendations"]) <= 3

        # 验证排序：分数高的在前
        scores = [item["score"] for item in result["recommendations"]]
        assert scores == sorted(scores, reverse=True)

    def test_compare_gpu_configs(self):
        """测试GPU配置对比"""
        gpu_configs = [
            {
                "gpu_id": "h100_80g",
                "name": "NVIDIA H100 80GB",
                "fp16_tflops": 1980.0,
                "vram_gb": 80.0,
                "interconnect_bandwidth_gbps": 900.0,
            },
            {
                "gpu_id": "a100_80g",
                "name": "NVIDIA A100 80GB",
                "fp16_tflops": 624.0,
                "vram_gb": 80.0,
                "interconnect_bandwidth_gbps": 600.0,
            },
        ]

        result = compare_gpu_configs(
            gpu_configs=gpu_configs,
            model_parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            parallel_strategy=ParallelStrategy.TP,
        )

        # 验证对比结果
        assert "comparisons" in result
        assert len(result["comparisons"]) == 2

        # H100应该比A100更快
        h100_time = next(
            item["training_time_hours"]
            for item in result["comparisons"]
            if item["gpu_id"] == "h100_80g"
        )
        a100_time = next(
            item["training_time_hours"]
            for item in result["comparisons"]
            if item["gpu_id"] == "a100_80g"
        )
        assert h100_time < a100_time


class TestOptimalGPUCount:
    """测试最优GPU数量估算"""

    def test_estimate_optimal_num_gpus(self):
        """测试最优GPU数量估算"""
        result = estimate_optimal_num_gpus(
            model_parameters_billion=70.0,
            gpu_tflops=1980.0,
            gpu_vram_gb=80.0,
            max_gpus=1024,
            parallel_strategy=ParallelStrategy.TP,
            interconnect_bandwidth_gbps=900.0,
        )

        # 应该返回合理的GPU数量
        assert "optimal_num_gpus" in result
        assert 1 <= result["optimal_num_gpus"] <= 1024

    def test_optimize_gpu_configuration(self):
        """测试GPU配置优化"""
        gpu_specs = [
            {
                "gpu_id": "h100_80g",
                "name": "NVIDIA H100 80GB",
                "fp16_tflops": 1980.0,
                "vram_gb": 80.0,
                "interconnect_bandwidth_gbps": 900.0,
                "cost_per_hour": 3.0,
            }
        ]

        result = optimize_gpu_configuration(
            gpu_specs=gpu_specs,
            model_parameters_billion=70.0,
            total_flops=8.4e23,
            max_cost_per_hour=30.0,
            max_training_time_hours=7 * 24,  # 7天
        )

        # 验证优化结果
        assert "optimal_config" in result
        assert "gpu_id" in result["optimal_config"]
        assert "num_gpus" in result["optimal_config"]


class TestNetworkBandwidth:
    """测试网络带宽"""

    def test_network_bandwidth_infiniband_hdr(self):
        """测试InfiniBand HDR带宽"""
        bandwidth = get_network_bandwidth(
            network_type=NetworkType.INFINIBAND,
            infiniband_generation=InfiniBandGeneration.HDR,
        )

        # HDR 200 Gb/s = 25 GB/s
        expected = 200.0 / 8
        assert bandwidth == expected

    def test_network_bandwidth_infiniband_edr(self):
        """测试InfiniBand EDR带宽"""
        bandwidth = get_network_bandwidth(
            network_type=NetworkType.INFINIBAND,
            infiniband_generation=InfiniBandGeneration.EDR,
        )

        # EDR 100 Gb/s = 12.5 GB/s
        expected = 100.0 / 8
        assert bandwidth == expected

    def test_network_bandwidth_ethernet_100g(self):
        """测试100GbE带宽"""
        bandwidth = get_network_bandwidth(
            network_type=NetworkType.ETHERNET,
            ethernet_speed=EthernetSpeed.G100,
        )

        # 100 Gb/s = 12.5 GB/s
        expected = 100.0 / 8
        assert bandwidth == expected

    def test_network_bandwidth_ethernet_25g(self):
        """测试25GbE带宽"""
        bandwidth = get_network_bandwidth(
            network_type=NetworkType.ETHERNET,
            ethernet_speed=EthernetSpeed.G25,
        )

        # 25 Gb/s = 3.125 GB/s
        expected = 25.0 / 8
        assert bandwidth == expected


class TestCrossNodeCommunication:
    """测试跨节点通信"""

    def test_cross_node_communication(self):
        """测试跨节点通信数据量"""
        result = calculate_cross_node_communication(
            num_nodes=4,
            gpus_per_node=8,
            model_parameters_billion=70.0,
            parallel_strategy=ParallelStrategy.TP,
            precision="fp16",
        )

        # 验证结果
        assert "communication_data_size" in result
        assert "communication_frequency" in result

    def test_cross_node_communication_time(self):
        """测试跨节点通信时间"""
        comm_time = calculate_cross_node_communication_time(
            num_nodes=4,
            gpus_per_node=8,
            model_parameters_billion=70.0,
            parallel_strategy=ParallelStrategy.TP,
            network_bandwidth_gbps=25.0,  # 100GbE
            intra_node_bandwidth_gbps=900.0,  # NVLink
            precision="fp16",
        )

        # 验证通信时间
        assert comm_time > 0


class TestNetworkEfficiency:
    """测试网络效率"""

    def test_network_efficiency_infiniband(self):
        """测试InfiniBand网络效率"""
        result = estimate_network_efficiency(
            num_nodes=4,
            gpus_per_node=8,
            model_parameters_billion=70.0,
            parallel_strategy=ParallelStrategy.TP,
            network_type=NetworkType.INFINIBAND,
            infiniband_generation=InfiniBandGeneration.HDR,
            topology=TopologyType.FULL_MESH,
        )

        # 验证结果
        assert "efficiency" in result
        assert "communication_overhead_ratio" in result

        # InfiniBand应该有较高效率
        assert result["efficiency"] > 0.5

    def test_network_efficiency_ethernet(self):
        """测试以太网网络效率"""
        result = estimate_network_efficiency(
            num_nodes=4,
            gpus_per_node=8,
            model_parameters_billion=70.0,
            parallel_strategy=ParallelStrategy.TP,
            network_type=NetworkType.ETHERNET,
            ethernet_speed=EthernetSpeed.G100,
            topology=TopologyType.TREE,
        )

        # 以太网效率应该较低
        assert 0.0 <= result["efficiency"] < 0.5


class TestNetworkFeasibility:
    """测试网络可行性"""

    def test_network_feasibility_infiniband(self):
        """测试InfiniBand网络可行性"""
        result = check_network_feasibility(
            num_nodes=4,
            gpus_per_node=8,
            model_parameters_billion=70.0,
            parallel_strategy=ParallelStrategy.TP,
            network_type=NetworkType.INFINIBAND,
            infiniband_generation=InfiniBandGeneration.HDR,
        )

        # InfiniBand应该可行
        assert result["feasible"] is True

    def test_network_feasibility_ethernet(self):
        """测试以太网网络可行性"""
        result = check_network_feasibility(
            num_nodes=8,
            gpus_per_node=8,
            model_parameters_billion=70.0,
            parallel_strategy=ParallelStrategy.TP,
            network_type=NetworkType.ETHERNET,
            ethernet_speed=EthernetSpeed.G100,
        )

        # 以太网 + TP可能不可行
        # 效率太低，应该不可行
        assert result["feasible"] is False or result["efficiency"] < 0.3


class TestNetworkComparison:
    """测试网络配置对比"""

    def test_compare_network_configurations(self):
        """测试网络配置对比"""
        configs = [
            {
                "name": "InfiniBand HDR",
                "network_type": NetworkType.INFINIBAND,
                "infiniband_generation": InfiniBandGeneration.HDR,
            },
            {
                "name": "Ethernet 100G",
                "network_type": NetworkType.ETHERNET,
                "ethernet_speed": EthernetSpeed.G100,
            },
        ]

        result = compare_network_configurations(
            configs=configs,
            num_nodes=4,
            gpus_per_node=8,
            model_parameters_billion=70.0,
            parallel_strategy=ParallelStrategy.TP,
        )

        # 验证对比结果
        assert "comparisons" in result
        assert len(result["comparisons"]) == 2

        # InfiniBand应该比以太网效率高
        ib_efficiency = next(
            item["efficiency"]
            for item in result["comparisons"]
            if item["name"] == "InfiniBand HDR"
        )
        eth_efficiency = next(
            item["efficiency"]
            for item in result["comparisons"]
            if item["name"] == "Ethernet 100G"
        )
        assert ib_efficiency > eth_efficiency


class TestNetworkRecommendation:
    """测试网络推荐"""

    def test_recommend_network_configuration(self):
        """测试网络配置推荐"""
        result = recommend_network_configuration(
            num_nodes=4,
            gpus_per_node=8,
            model_parameters_billion=70.0,
            parallel_strategy=ParallelStrategy.TP,
            max_efficiency_threshold=0.5,
        )

        # 验证推荐结果
        assert "recommended_network" in result
        assert "efficiency" in result

    def test_recommend_network_high_requirements(self):
        """测试高要求场景的网络推荐"""
        result = recommend_network_configuration(
            num_nodes=8,
            gpus_per_node=8,
            model_parameters_billion=175.0,  # GPT-3
            parallel_strategy=ParallelStrategy.TP,
            max_efficiency_threshold=0.7,
        )

        # 高要求应该推荐高性能网络
        assert "recommended_network" in result


class TestRealWorldScenarios:
    """测试真实场景"""

    def test_multi_node_infiniband(self):
        """测试多节点 + InfiniBand场景"""
        result = check_network_feasibility(
            num_nodes=8,
            gpus_per_node=8,
            model_parameters_billion=70.0,
            parallel_strategy=ParallelStrategy.TP,
            network_type=NetworkType.INFINIBAND,
            infiniband_generation=InfiniBandGeneration.HDR,
        )

        # 8节点 + InfiniBand HDR应该可行
        assert result["feasible"] is True or result["efficiency"] > 0.4

    def test_multi_node_ethernet(self):
        """测试多节点 + 以太网场景"""
        result = check_network_feasibility(
            num_nodes=8,
            gpus_per_node=8,
            model_parameters_billion=70.0,
            parallel_strategy=ParallelStrategy.TP,
            network_type=NetworkType.ETHERNET,
            ethernet_speed=EthernetSpeed.G100,
        )

        # 8节点 + 以太网 + TP应该不可行
        assert result["feasible"] is False or result["efficiency"] < 0.3

    def test_gpu_recommendation_llama70b(self):
        """测试LLaMA 70B GPU推荐"""
        gpu_specs = [
            {
                "gpu_id": "h100_80g",
                "name": "NVIDIA H100 80GB",
                "fp16_tflops": 1980.0,
                "interconnect_bandwidth_gbps": 900.0,
                "vram_gb": 80.0,
                "cost_per_hour": 3.0,
            },
            {
                "gpu_id": "a100_80g",
                "name": "NVIDIA A100 80GB",
                "fp16_tflops": 624.0,
                "interconnect_bandwidth_gbps": 600.0,
                "vram_gb": 80.0,
                "cost_per_hour": 3.5,
            },
        ]

        result = recommend_gpu_configurations(
            gpu_specs=gpu_specs,
            model_parameters_billion=70.0,
            total_flops=8.4e23,
            parallel_strategy=ParallelStrategy.TP,
            max_cost_per_hour=100.0,
            top_n=2,
        )

        # 应该推荐H100（效率最高）
        assert "recommendations" in result
        if len(result["recommendations"]) > 0:
            assert result["recommendations"][0]["gpu_id"] == "h100_80g"
