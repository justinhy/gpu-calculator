"""通信效率估算算法单元测试

测试不同并行策略的通信效率对训练时间的影响。
"""

import pytest
from src.algorithms.communication_efficiency import (
    get_communication_frequency_multiplier,
    get_communication_data_size,
    calculate_communication_time,
    calculate_computation_time,
    estimate_communication_efficiency,
    compare_strategy_efficiency,
    recommend_strategy,
    ParallelStrategy,
    InterconnectType,
)


class TestCommunicationFrequency:
    """测试通信频率乘数"""

    def test_frequency_multiplier_dp(self):
        """测试DP策略的通信频率"""
        multiplier = get_communication_frequency_multiplier(
            strategy=ParallelStrategy.DP, num_gpus=8, num_layers=80
        )

        # DP每step同步一次
        assert multiplier == 1.0

    def test_frequency_multiplier_tp(self):
        """测试TP策略的通信频率"""
        multiplier = get_communication_frequency_multiplier(
            strategy=ParallelStrategy.TP, num_gpus=8, num_layers=80
        )

        # TP每层同步一次
        assert multiplier == 80

    def test_frequency_multiplier_pp(self):
        """测试PP策略的通信频率"""
        multiplier = get_communication_frequency_multiplier(
            strategy=ParallelStrategy.PP, num_gpus=8, num_layers=80
        )

        # PP通信频率 = num_layers / num_gpus
        expected = 80 / 8
        assert multiplier == expected

    def test_frequency_multiplier_hybrid(self):
        """测试混合策略的通信频率"""
        multiplier = get_communication_frequency_multiplier(
            strategy=ParallelStrategy.HYBRID, num_gpus=8, num_layers=80
        )

        # 混合策略频率最高
        assert multiplier > 1.0


class TestCommunicationDataSize:
    """测试通信数据量"""

    def test_data_size_dp(self):
        """测试DP策略的通信数据量"""
        data_size = get_communication_data_size(
            strategy=ParallelStrategy.DP,
            parameters_billion=70.0,
            num_gpus=8,
            precision="fp16",
        )

        # DP主要通信梯度数据
        # 每个GPU的梯度 = 70B / 8 × 2 bytes
        expected = 70.0e9 / 8 * 2
        assert abs(data_size - expected) < 1e9  # 允许1GB误差

    def test_data_size_tp(self):
        """测试TP策略的通信数据量"""
        data_size = get_communication_data_size(
            strategy=ParallelStrategy.TP,
            parameters_billion=70.0,
            num_gpus=8,
            precision="fp16",
        )

        # TP通信激活值和部分梯度
        assert data_size > 0

    def test_data_size_pp(self):
        """测试PP策略的通信数据量"""
        data_size = get_communication_data_size(
            strategy=ParallelStrategy.PP,
            parameters_billion=70.0,
            num_gpus=8,
            precision="fp16",
        )

        # PP通信激活值
        assert data_size > 0

    def test_data_size_precision_effect(self):
        """测试精度对数据量的影响"""
        base_params = {
            "strategy": ParallelStrategy.DP,
            "parameters_billion": 70.0,
            "num_gpus": 8,
        }

        data_fp32 = get_communication_data_size(**base_params, precision="fp32")
        data_fp16 = get_communication_data_size(**base_params, precision="fp16")

        # FP32应该是FP16的2倍
        assert abs(data_fp32 - 2 * data_fp16) < 1e8


class TestCommunicationTime:
    """测试通信时间"""

    def test_communication_time_nvlink(self):
        """测试NVLink带宽下的通信时间"""
        comm_time = calculate_communication_time(
            data_size=10e9,  # 10GB
            bandwidth_gbps=900.0,  # NVLink 5.0
        )

        # 通信时间 = 数据大小 / 带宽
        expected = 10e9 / (900e9)  # 秒
        assert abs(comm_time - expected) < 0.01

    def test_communication_time_pcie(self):
        """测试PCIe带宽下的通信时间"""
        comm_time = calculate_communication_time(
            data_size=10e9,  # 10GB
            bandwidth_gbps=64.0,  # PCIe 4.0
        )

        # 通信时间 = 数据大小 / 带宽
        expected = 10e9 / (64e9)  # 秒
        assert abs(comm_time - expected) < 0.1

    def test_communication_time_nvlink_vs_pcie(self):
        """比较NVLink和PCIe的通信时间"""
        comm_nvlink = calculate_communication_time(data_size=10e9, bandwidth_gbps=900.0)
        comm_pcie = calculate_communication_time(data_size=10e9, bandwidth_gbps=64.0)

        # PCIe通信时间应该远大于NVLink
        assert comm_pcie > comm_nvlink
        assert comm_pcie / comm_nvlink > 10  # 至少10倍差距


class TestComputationTime:
    """测试计算时间"""

    def test_computation_time(self):
        """测试计算时间"""
        comp_time = calculate_computation_time(
            total_flops=1e18,
            num_gpus=8,
            gpu_tflops=100.0,
            utilization=0.35,
        )

        # 计算时间 = FLOPs / (GPU数量 × GPU_FLOPs × 利用率)
        expected = 1e18 / (8 * 100e12 * 0.35)
        assert abs(comp_time - expected) < expected * 0.1  # 10%误差

    def test_computation_time_multiple_gpus(self):
        """测试多GPU计算时间"""
        comp_1_gpu = calculate_computation_time(
            total_flops=1e18, num_gpus=1, gpu_tflops=100.0, utilization=0.35
        )
        comp_8_gpus = calculate_computation_time(
            total_flops=1e18, num_gpus=8, gpu_tflops=100.0, utilization=0.35
        )

        # 8GPU应该比1GPU快约8倍
        assert abs(comp_1_gpu / comp_8_gpus - 8.0) < 1.0


class TestCommunicationEfficiency:
    """测试通信效率"""

    def test_efficiency_nvlink_dp(self):
        """测试NVLink + DP的通信效率"""
        result = estimate_communication_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=1980.0,
            strategy=ParallelStrategy.DP,
            interconnect_type=InterconnectType.NVLINK,
            bandwidth_gbps=900.0,
        )

        # 验证结果结构
        assert "computation_time" in result
        assert "communication_time" in result
        assert "communication_overhead_ratio" in result
        assert "efficiency" in result

        # NVLink + DP应该非常高效
        assert result["efficiency"] > 0.9  # 效率应该>90%

    def test_efficiency_pcie_tp(self):
        """测试PCIe + TP的通信效率"""
        result = estimate_communication_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=330.2,
            strategy=ParallelStrategy.TP,
            interconnect_type=InterconnectType.PCIE,
            bandwidth_gbps=64.0,
        )

        # PCIe + TP应该效率很低
        assert result["efficiency"] < 0.5  # 效率应该<50%

    def test_efficiency_hccs_tp(self):
        """测试HCCS + TP的通信效率"""
        result = estimate_communication_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=313.0,
            strategy=ParallelStrategy.TP,
            interconnect_type=InterconnectType.HCCS,
            bandwidth_gbps=400.0,
        )

        # HCCS + TP应该中等效率
        assert 0.4 <= result["efficiency"] < 0.9

    def test_efficiency_nvlink_vs_pcie(self):
        """比较NVLink和PCIe的通信效率"""
        base_params = {
            "parameters_billion": 70.0,
            "total_flops": 8.4e23,
            "num_gpus": 8,
            "gpu_tflops": 1980.0,
            "strategy": ParallelStrategy.TP,
        }

        result_nvlink = estimate_communication_efficiency(
            **base_params,
            interconnect_type=InterconnectType.NVLINK,
            bandwidth_gbps=900.0,
        )
        result_pcie = estimate_communication_efficiency(
            **base_params,
            interconnect_type=InterconnectType.PCIE,
            bandwidth_gbps=64.0,
        )

        # NVLink效率应该远高于PCIe
        assert result_nvlink["efficiency"] > result_pcie["efficiency"]
        assert result_nvlink["efficiency"] / result_pcie["efficiency"] > 3.0


class TestStrategyComparison:
    """测试策略对比"""

    def test_compare_strategies_nvlink(self):
        """测试在NVLink下的策略对比"""
        result = compare_strategy_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=1980.0,
            bandwidth_gbps=900.0,
            strategies=[
                ParallelStrategy.DP,
                ParallelStrategy.TP,
                ParallelStrategy.PP,
            ],
        )

        # 验证结果结构
        assert "comparisons" in result
        assert len(result["comparisons"]) == 3

        # 验证排序：效率高的在前
        efficiencies = [item["efficiency"] for item in result["comparisons"]]
        assert efficiencies == sorted(efficiencies, reverse=True)

    def test_compare_strategies_pcie(self):
        """测试在PCIe下的策略对比"""
        result = compare_strategy_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=330.2,
            bandwidth_gbps=64.0,
            strategies=[
                ParallelStrategy.DP,
                ParallelStrategy.TP,
            ],
        )

        # PCIe下DP应该比TP效率高
        dp_efficiency = next(
            item["efficiency"]
            for item in result["comparisons"]
            if item["strategy"] == ParallelStrategy.DP
        )
        tp_efficiency = next(
            item["efficiency"]
            for item in result["comparisons"]
            if item["strategy"] == ParallelStrategy.TP
        )

        assert dp_efficiency > tp_efficiency


class TestStrategyRecommendation:
    """测试策略推荐"""

    def test_recommend_nvlink(self):
        """测试在NVLink下的策略推荐"""
        result = recommend_strategy(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=1980.0,
            bandwidth_gbps=900.0,
        )

        # 应该推荐最佳策略
        assert "recommended_strategy" in result
        assert "recommended_strategy_efficiency" in result

    def test_recommend_pcie(self):
        """测试在PCIe下的策略推荐"""
        result = recommend_strategy(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=330.2,
            bandwidth_gbps=64.0,
        )

        # 在低带宽下应该推荐DP或PP（不是TP）
        assert "recommended_strategy" in result
        # PCIe + TP不可行，应该推荐DP或PP
        assert result["recommended_strategy"] != ParallelStrategy.TP


class TestRealWorldScenarios:
    """测试真实场景"""

    def test_nvidia_h100_tp_nvlink(self):
        """测试NVIDIA H100 + TP + NVLink"""
        result = estimate_communication_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=1980.0,
            strategy=ParallelStrategy.TP,
            interconnect_type=InterconnectType.NVLINK,
            bandwidth_gbps=900.0,
        )

        # H100 + NVLink + TP应该非常高效
        assert result["efficiency"] > 0.85  # 效率应该>85%

    def test_nvidia_rtx4090_tp_pcie(self):
        """测试NVIDIA RTX 4090 + TP + PCIe 4.0"""
        result = estimate_communication_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=330.2,
            strategy=ParallelStrategy.TP,
            interconnect_type=InterconnectType.PCIE,
            bandwidth_gbps=64.0,
        )

        # RTX 4090 + PCIe + TP应该效率很低
        assert result["efficiency"] < 0.3  # 效率应该<30%

    def test_nvidia_rtx4090_dp_pcie(self):
        """测试NVIDIA RTX 4090 + DP + PCIe 4.0"""
        result = estimate_communication_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=330.2,
            strategy=ParallelStrategy.DP,
            interconnect_type=InterconnectType.PCIE,
            bandwidth_gbps=64.0,
        )

        # RTX 4090 + PCIe + DP应该可行
        assert result["efficiency"] > 0.7  # 效率应该>70%

    def test_huawei_ascend_hccs(self):
        """测试华为昇腾910B3 + HCCS"""
        result = estimate_communication_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=313.0,
            strategy=ParallelStrategy.TP,
            interconnect_type=InterconnectType.HCCS,
            bandwidth_gbps=400.0,
        )

        # 昇腾910B3 + HCCS应该中等效率
        assert 0.5 <= result["efficiency"] < 0.9

    def test_maxia_metaxlink(self):
        """测试沐曦C500 + MetaXLink"""
        result = estimate_communication_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=280.0,
            strategy=ParallelStrategy.TP,
            interconnect_type=InterconnectType.METAXLINK,
            bandwidth_gbps=700.0,
        )

        # 沐曦C500 + MetaXLink应该高效
        assert result["efficiency"] > 0.7  # 效率应该>70%


class TestCommunicationAccuracy:
    """测试通信效率估算准确性"""

    def test_nvlink_tp_efficiency_accuracy(self):
        """验证NVLink + TP的效率估算准确性

        根据研究，NVLink 900GB/s + TP策略下通信开销约10-15%，效率约85-90%。

        允许误差：< 15%
        """
        result = estimate_communication_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=1980.0,
            strategy=ParallelStrategy.TP,
            interconnect_type=InterconnectType.NVLINK,
            bandwidth_gbps=900.0,
        )

        # 理论值：85-90%
        theoretical_efficiency = 0.875

        # 计算误差
        error_ratio = (
            abs(result["efficiency"] - theoretical_efficiency) / theoretical_efficiency
        )

        # 验证误差 < 15%
        assert error_ratio < 0.15, f"通信效率估算误差: {error_ratio * 100:.2f}%"

    def test_pcie_tp_efficiency_accuracy(self):
        """验证PCIe + TP的效率估算准确性

        根据研究，PCIe 64GB/s + TP策略下通信开销约70-80%，效率仅20-30%。

        允许误差：< 30%
        """
        result = estimate_communication_efficiency(
            parameters_billion=70.0,
            total_flops=8.4e23,
            num_gpus=8,
            gpu_tflops=330.2,
            strategy=ParallelStrategy.TP,
            interconnect_type=InterconnectType.PCIE,
            bandwidth_gbps=64.0,
        )

        # 理论值：20-30%
        theoretical_efficiency = 0.25

        # 计算误差
        error_ratio = (
            abs(result["efficiency"] - theoretical_efficiency) / theoretical_efficiency
        )

        # 验证误差 < 30%
        assert error_ratio < 0.3, f"通信效率估算误差: {error_ratio * 100:.2f}%"
