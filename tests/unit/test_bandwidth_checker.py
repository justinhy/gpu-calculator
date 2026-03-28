"""卡间带宽检查算法单元测试

测试GPU互联带宽对训练效率的影响。
"""

import pytest
from src.algorithms.bandwidth_checker import (
    get_bandwidth_level,
    calculate_communication_overhead_ratio,
    estimate_training_efficiency,
    check_bandwidth_feasibility,
    compare_bandwidth_efficiency,
    get_bandwidth_recommendation,
    BandwidthLevel,
    InterconnectType,
    ParallelStrategy,
)


class TestBandwidthLevel:
    """测试带宽等级判定"""

    def test_bandwidth_level_nvlink5(self):
        """测试NVLink 5.0带宽等级"""
        level = get_bandwidth_level(900.0)

        assert level == BandwidthLevel.L1

    def test_bandwidth_level_nvlink4(self):
        """测试NVLink 4.0带宽等级"""
        level = get_bandwidth_level(600.0)

        assert level == BandwidthLevel.L2

    def test_bandwidth_level_nvlink3(self):
        """测试NVLink 3.0带宽等级"""
        level = get_bandwidth_level(300.0)

        assert level == BandwidthLevel.L3

    def test_bandwidth_level_hccs(self):
        """测试HCCS带宽等级"""
        level = get_bandwidth_level(400.0)

        assert level == BandwidthLevel.L4

    def test_bandwidth_level_metaxlink(self):
        """测试MetaXLink带宽等级"""
        level = get_bandwidth_level(700.0)

        assert level == BandwidthLevel.L5

    def test_bandwidth_level_pcie5(self):
        """测试PCIe 5.0带宽等级"""
        level = get_bandwidth_level(128.0)

        assert level == BandwidthLevel.L6

    def test_bandwidth_level_pcie4(self):
        """测试PCIe 4.0带宽等级（低于阈值）"""
        level = get_bandwidth_level(64.0)

        # PCIe 4.0应该映射到最低等级或特殊处理
        assert level == BandwidthLevel.L6  # 假设低于128都归为L6

    def test_bandwidth_level_edge_cases(self):
        """测试边界情况"""
        # 刚好等于阈值
        assert get_bandwidth_level(900.0) == BandwidthLevel.L1
        assert get_bandwidth_level(128.0) == BandwidthLevel.L6

        # 略高于阈值
        assert get_bandwidth_level(900.1) == BandwidthLevel.L1
        assert get_bandwidth_level(128.1) == BandwidthLevel.L6

        # 略低于阈值
        assert get_bandwidth_level(899.9) == BandwidthLevel.L2
        assert get_bandwidth_level(127.9) == BandwidthLevel.L6


class TestCommunicationOverhead:
    """测试通信开销计算"""

    def test_dp_overhead_nvlink(self):
        """测试DP策略在NVLink下的通信开销"""
        overhead_ratio = calculate_communication_overhead_ratio(
            parallel_strategy=ParallelStrategy.DP,
            bandwidth_gbps=900.0,  # NVLink 5.0
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # DP在NVLink下通信开销应该较小
        assert 0.0 <= overhead_ratio < 1.0

    def test_tp_overhead_nvlink(self):
        """测试TP策略在NVLink下的通信开销"""
        overhead_ratio = calculate_communication_overhead_ratio(
            parallel_strategy=ParallelStrategy.TP,
            bandwidth_gbps=900.0,  # NVLink 5.0
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # TP通信频率高，开销应该比DP大
        assert overhead_ratio > 0.0

    def test_tp_overhead_pcie(self):
        """测试TP策略在PCIe下的通信开销"""
        overhead_ratio = calculate_communication_overhead_ratio(
            parallel_strategy=ParallelStrategy.TP,
            bandwidth_gbps=64.0,  # PCIe 4.0
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # PCIe带宽低，TP开销应该非常大
        assert overhead_ratio > 0.5  # 应该超过50%

    def test_dp_vs_tp_overhead(self):
        """比较DP和TP的通信开销"""
        base_params = {
            "bandwidth_gbps": 900.0,  # NVLink
            "num_gpus": 8,
            "model_parameters_billion": 70.0,
        }

        dp_overhead = calculate_communication_overhead_ratio(
            parallel_strategy=ParallelStrategy.DP, **base_params
        )
        tp_overhead = calculate_communication_overhead_ratio(
            parallel_strategy=ParallelStrategy.TP, **base_params
        )

        # TP开销应该大于DP
        assert tp_overhead > dp_overhead

    def test_overhead_effect_gpu_count(self):
        """测试GPU数量对通信开销的影响"""
        base_params = {
            "parallel_strategy": ParallelStrategy.TP,
            "bandwidth_gbps": 900.0,
            "model_parameters_billion": 70.0,
        }

        overhead_4 = calculate_communication_overhead_ratio(num_gpus=4, **base_params)
        overhead_8 = calculate_communication_overhead_ratio(num_gpus=8, **base_params)
        overhead_16 = calculate_communication_overhead_ratio(num_gpus=16, **base_params)

        # GPU越多，通信开销越大
        assert overhead_4 < overhead_8 < overhead_16


class TestTrainingEfficiency:
    """测试训练效率估算"""

    def test_efficiency_high_bandwidth(self):
        """测试高带宽下的训练效率"""
        efficiency = estimate_training_efficiency(
            bandwidth_gbps=900.0,  # NVLink 5.0
            parallel_strategy=ParallelStrategy.DP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # 高带宽下效率应该很高
        assert 0.7 <= efficiency <= 1.0  # 效率应该在70-100%之间

    def test_efficiency_low_bandwidth(self):
        """测试低带宽下的训练效率"""
        efficiency = estimate_training_efficiency(
            bandwidth_gbps=64.0,  # PCIe 4.0
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # 低带宽下效率应该很低
        assert 0.0 <= efficiency < 0.5  # 效率应该低于50%

    def test_efficiency_nvlink_vs_pcie(self):
        """比较NVLink和PCIe的效率"""
        base_params = {
            "parallel_strategy": ParallelStrategy.TP,
            "num_gpus": 8,
            "model_parameters_billion": 70.0,
        }

        efficiency_nvlink = estimate_training_efficiency(
            bandwidth_gbps=900.0, **base_params
        )
        efficiency_pcie = estimate_training_efficiency(
            bandwidth_gbps=64.0, **base_params
        )

        # NVLink效率应该远高于PCIe
        assert efficiency_nvlink > efficiency_pcie
        assert efficiency_nvlink / efficiency_pcie > 2.0  # 至少2倍差距


class TestBandwidthFeasibility:
    """测试带宽可行性检查"""

    def test_feasibility_nvlink_tp(self):
        """测试NVLink + TP策略的可行性"""
        result = check_bandwidth_feasibility(
            interconnect_type=InterconnectType.NVLINK,
            bandwidth_gbps=900.0,
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # NVLink + TP应该是可行的
        assert result["feasible"] is True
        assert "efficiency" in result
        assert result["efficiency"] > 0.5  # 效率应该>50%

    def test_feasibility_pcie_tp(self):
        """测试PCIe + TP策略的可行性"""
        result = check_bandwidth_feasibility(
            interconnect_type=InterconnectType.PCIE,
            bandwidth_gbps=64.0,
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # PCIe + TP应该是不可行的
        assert result["feasible"] is False
        assert "reason" in result
        assert "带宽不足" in result["reason"] or "通信开销" in result["reason"]

    def test_feasibility_pcie_dp(self):
        """测试PCIe + DP策略的可行性"""
        result = check_bandwidth_feasibility(
            interconnect_type=InterconnectType.PCIE,
            bandwidth_gbps=64.0,
            parallel_strategy=ParallelStrategy.DP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # PCIe + DP应该是可行的（DP通信频率低）
        assert result["feasible"] is True

    def test_feasibility_hccs(self):
        """测试HCCS带宽的可行性"""
        result = check_bandwidth_feasibility(
            interconnect_type=InterconnectType.HCCS,
            bandwidth_gbps=400.0,
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # HCCS 400GB/s应该可行但效率中等
        assert 0.4 <= result["efficiency"] < 1.0


class TestBandwidthComparison:
    """测试带宽效率对比"""

    def test_compare_bandwidth_efficiency(self):
        """对比不同带宽的效率"""
        configs = [
            {"bandwidth_gbps": 900.0, "name": "NVLink 5.0"},
            {"bandwidth_gbps": 600.0, "name": "NVLink 4.0"},
            {"bandwidth_gbps": 128.0, "name": "PCIe 5.0"},
            {"bandwidth_gbps": 64.0, "name": "PCIe 4.0"},
        ]

        result = compare_bandwidth_efficiency(
            configs=configs,
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # 验证结果结构
        assert "comparisons" in result
        assert len(result["comparisons"]) == 4

        # 验证排序：效率高的在前
        efficiencies = [item["efficiency"] for item in result["comparisons"]]
        assert efficiencies == sorted(efficiencies, reverse=True)

    def test_compare_nvlink_pcie(self):
        """对比NVLink和PCIe的效率"""
        configs = [
            {"bandwidth_gbps": 900.0, "name": "NVLink 5.0"},
            {"bandwidth_gbps": 64.0, "name": "PCIe 4.0"},
        ]

        result = compare_bandwidth_efficiency(
            configs=configs,
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # NVLink应该比PCIe效率高
        assert (
            result["comparisons"][0]["efficiency"]
            > result["comparisons"][1]["efficiency"]
        )


class TestBandwidthRecommendation:
    """测试带宽推荐"""

    def test_recommend_bandwidth_nvlink(self):
        """测试推荐NVLink带宽"""
        result = get_bandwidth_recommendation(
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # 应该推荐高带宽
        assert "recommended_bandwidth_gbps" in result
        assert "recommended_interconnect" in result
        assert result["recommended_bandwidth_gbps"] >= 600.0  # 至少NVLink 4.0

    def test_recommend_bandwidth_dp(self):
        """测试DP策略的带宽推荐"""
        result = get_bandwidth_recommendation(
            parallel_strategy=ParallelStrategy.DP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # DP对带宽要求较低，可以推荐PCIe
        assert "recommended_bandwidth_gbps" in result

    def test_recommend_bandwidth_small_model(self):
        """测试小模型的带宽推荐"""
        result = get_bandwidth_recommendation(
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=4,
            model_parameters_billion=7.0,
        )

        # 小模型对带宽要求较低
        assert "recommended_bandwidth_gbps" in result


class TestRealWorldScenarios:
    """测试真实场景"""

    def test_nvidia_h100_nvlink(self):
        """测试NVIDIA H100 + NVLink"""
        result = check_bandwidth_feasibility(
            interconnect_type=InterconnectType.NVLINK,
            bandwidth_gbps=900.0,
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # H100 + NVLink应该非常高效
        assert result["feasible"] is True
        assert result["efficiency"] > 0.8  # 效率应该>80%

    def test_nvidia_rtx5090_pcie(self):
        """测试NVIDIA RTX 5090 + PCIe 5.0"""
        result = check_bandwidth_feasibility(
            interconnect_type=InterconnectType.PCIE,
            bandwidth_gbps=128.0,
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # RTX 5090 + PCIe 5.0可能勉强可行
        assert "efficiency" in result

    def test_nvidia_rtx4090_pcie(self):
        """测试NVIDIA RTX 4090 + PCIe 4.0"""
        result = check_bandwidth_feasibility(
            interconnect_type=InterconnectType.PCIE,
            bandwidth_gbps=64.0,
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # RTX 4090 + PCIe 4.0 + TP应该不可行
        assert result["feasible"] is False

    def test_huawei_ascend_hccs(self):
        """测试华为昇腾910B3 + HCCS"""
        result = check_bandwidth_feasibility(
            interconnect_type=InterconnectType.HCCS,
            bandwidth_gbps=400.0,
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # 昇腾910B3 + HCCS应该可行
        assert 0.4 <= result["efficiency"] < 1.0

    def test_maxia_metaxlink(self):
        """测试沐曦C500 + MetaXLink"""
        result = check_bandwidth_feasibility(
            interconnect_type=InterconnectType.METAXLINK,
            bandwidth_gbps=700.0,
            parallel_strategy=ParallelStrategy.TP,
            num_gpus=8,
            model_parameters_billion=70.0,
        )

        # 沐曦C500 + MetaXLink应该高效
        assert result["feasible"] is True
        assert result["efficiency"] > 0.6  # 效率应该>60%
