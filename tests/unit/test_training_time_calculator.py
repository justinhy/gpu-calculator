"""训练时间估算算法单元测试

测试GPU规格、并行策略和通信开销对训练时间的影响。
"""

import pytest
from src.algorithms.training_time_calculator import (
    calculate_training_time,
    estimate_llm_training_time,
    estimate_parallel_training_time,
    ModelType,
    ParallelStrategy,
    Precision,
)


class TestTrainingTimeBasic:
    """测试基础训练时间计算"""

    def test_training_time_basic(self):
        """测试基础训练时间计算

        公式：时间 = 总FLOPs / (GPU数量 × GPU_FLOPs × 利用率)
        """
        result = calculate_training_time(
            total_flops=1e18,
            gpu_tflops=100.0,
            num_gpus=1,
            model_type=ModelType.LLM,
            precision=Precision.BF16,
            utilization_level="medium",
            communication_overhead_ratio=0.0,
        )

        # 验证时间计算
        assert result["total_flops"] == 1e18
        assert result["num_gpus"] == 1
        assert result["hours"] > 0
        assert result["days"] > 0

        # 基础公式验证（考虑BF16的2x Tensor Core加速）
        utilization = 0.35  # LLM medium
        precision_factor = 2.0  # BF16加速
        expected_hours = 1e18 / (1 * 100e12 * precision_factor * utilization) / 3600
        assert abs(result["hours"] - expected_hours) < expected_hours * 0.1  # 10%误差

    def test_training_time_multiple_gpus(self):
        """测试多GPU训练时间"""
        result_1_gpu = calculate_training_time(
            total_flops=1e18,
            gpu_tflops=100.0,
            num_gpus=1,
            model_type=ModelType.LLM,
            precision=Precision.BF16,
            utilization_level="medium",
            communication_overhead_ratio=0.0,
        )

        result_8_gpus = calculate_training_time(
            total_flops=1e18,
            gpu_tflops=100.0,
            num_gpus=8,
            model_type=ModelType.LLM,
            precision=Precision.BF16,
            utilization_level="medium",
            communication_overhead_ratio=0.0,
        )

        # 8 GPU应该比1 GPU快约8倍（理想情况）
        assert result_8_gpus["hours"] < result_1_gpu["hours"]
        assert abs(result_1_gpu["hours"] / result_8_gpus["hours"] - 8.0) < 1.0

    def test_training_time_with_communication_overhead(self):
        """测试带通信开销的训练时间"""
        result_no_overhead = calculate_training_time(
            total_flops=1e18,
            gpu_tflops=100.0,
            num_gpus=8,
            model_type=ModelType.LLM,
            precision=Precision.BF16,
            utilization_level="medium",
            communication_overhead_ratio=0.0,
        )

        result_with_overhead = calculate_training_time(
            total_flops=1e18,
            gpu_tflops=100.0,
            num_gpus=8,
            model_type=ModelType.LLM,
            precision=Precision.BF16,
            utilization_level="medium",
            communication_overhead_ratio=0.5,  # 50%通信开销
        )

        # 通信开销应该增加训练时间
        assert result_with_overhead["hours"] > result_no_overhead["hours"]
        # 50%开销应该大约是原来的2倍
        assert (
            abs(result_with_overhead["hours"] - 2 * result_no_overhead["hours"])
            < result_no_overhead["hours"] * 0.2
        )


class TestUtilizationLevels:
    """测试不同利用率级别"""

    def test_utilization_levels_llm(self):
        """测试LLM不同利用率级别"""
        base_params = {
            "total_flops": 1e18,
            "gpu_tflops": 100.0,
            "num_gpus": 1,
            "model_type": ModelType.LLM,
            "precision": Precision.BF16,
            "communication_overhead_ratio": 0.0,
        }

        result_low = calculate_training_time(**base_params, utilization_level="low")
        result_medium = calculate_training_time(
            **base_params, utilization_level="medium"
        )
        result_high = calculate_training_time(**base_params, utilization_level="high")

        # 利用率越高，时间越短
        assert result_low["hours"] > result_medium["hours"] > result_high["hours"]

        # low: 0.30, medium: 0.35, high: 0.40
        # 时间比应该约为: 1/0.30 : 1/0.35 : 1/0.40 = 3.33 : 2.86 : 2.50
        assert abs(result_low["hours"] / result_medium["hours"] - 0.35 / 0.30) < 0.1
        assert abs(result_medium["hours"] / result_high["hours"] - 0.40 / 0.35) < 0.1

    def test_utilization_levels_cnn(self):
        """测试CNN不同利用率级别"""
        base_params = {
            "total_flops": 1e18,
            "gpu_tflops": 100.0,
            "num_gpus": 1,
            "model_type": ModelType.CNN,
            "precision": Precision.FP16,
            "communication_overhead_ratio": 0.0,
        }

        result_low = calculate_training_time(**base_params, utilization_level="low")
        result_medium = calculate_training_time(
            **base_params, utilization_level="medium"
        )
        result_high = calculate_training_time(**base_params, utilization_level="high")

        # CNN利用率比LLM高
        assert result_low["hours"] > result_medium["hours"] > result_high["hours"]


class TestPrecisionEffect:
    """测试不同精度对训练时间的影响"""

    def test_precision_effect(self):
        """测试FP16 vs BF16 vs FP32"""
        base_params = {
            "total_flops": 1e18,
            "gpu_tflops": 100.0,
            "num_gpus": 1,
            "model_type": ModelType.LLM,
            "utilization_level": "medium",
            "communication_overhead_ratio": 0.0,
        }

        result_fp32 = calculate_training_time(**base_params, precision=Precision.FP32)
        result_bf16 = calculate_training_time(**base_params, precision=Precision.BF16)
        result_fp16 = calculate_training_time(**base_params, precision=Precision.FP16)

        # FP16和BF16应该比FP32快（约2倍）
        assert result_bf16["hours"] < result_fp32["hours"]
        assert result_fp16["hours"] < result_fp32["hours"]
        assert abs(result_fp32["hours"] / result_bf16["hours"] - 2.0) < 0.3


class TestParallelStrategies:
    """测试不同并行策略"""

    def test_dp_vs_tp_strategy(self):
        """测试DP vs TP策略"""
        # 使用estimate_parallel_training_time测试不同策略
        result_dp = estimate_parallel_training_time(
            total_flops=1e18,
            gpu_tflops=100.0,
            num_gpus=8,
            strategy=ParallelStrategy.DP,
            interconnect_bandwidth_gbps=900.0,  # NVLink
            model_parameters_billion=70.0,
        )

        result_tp = estimate_parallel_training_time(
            total_flops=1e18,
            gpu_tflops=100.0,
            num_gpus=8,
            strategy=ParallelStrategy.TP,
            interconnect_bandwidth_gbps=900.0,  # NVLink
            model_parameters_billion=70.0,
        )

        # TP由于通信更频繁，可能比DP慢
        assert result_tp["hours"] >= result_dp["hours"]
        assert (
            result_dp["communication_overhead_ratio"]
            < result_tp["communication_overhead_ratio"]
        )

    def test_pcie_bandwidth_effect(self):
        """测试PCIe带宽对训练时间的影响"""
        # 高带宽（NVLink）
        result_nvlink = estimate_parallel_training_time(
            total_flops=1e18,
            gpu_tflops=100.0,
            num_gpus=8,
            strategy=ParallelStrategy.TP,
            interconnect_bandwidth_gbps=900.0,  # NVLink
            model_parameters_billion=70.0,
        )

        # 低带宽（PCIe）
        result_pcie = estimate_parallel_training_time(
            total_flops=1e18,
            gpu_tflops=100.0,
            num_gpus=8,
            strategy=ParallelStrategy.TP,
            interconnect_bandwidth_gbps=64.0,  # PCIe 4.0
            model_parameters_billion=70.0,
        )

        # PCIe带宽低，通信开销大，训练时间应该更长
        assert result_pcie["hours"] > result_nvlink["hours"]
        assert (
            result_pcie["communication_overhead_ratio"]
            > result_nvlink["communication_overhead_ratio"]
        )


class TestLLMTrainingTime:
    """测试LLM训练时间估算"""

    def test_llama70b_training_time(self):
        """测试LLaMA 70B训练时间估算"""
        # LLaMA 70B训练FLOPs
        from src.algorithms.flops_calculator import (
            calculate_flops_transformer,
            Precision,
        )

        flops_result = calculate_flops_transformer(
            parameters_billion=70.0, num_tokens=2e12, precision=Precision.BF16
        )

        result = estimate_llm_training_time(
            total_flops=flops_result["total_flops"],
            gpu_tflops=1980.0,  # H100 FP16/BF16
            num_gpus=512,  # 假设使用512张H100
            precision=Precision.BF16,
            bandwidth_gbps=900.0,  # NVLink
        )

        # 训练时间应该在合理范围内（几周到几个月）
        assert result["hours"] > 0
        assert result["days"] > 0
        assert result["hours"] < 365 * 24  # 不应该超过1年

    def test_llama7b_training_time(self):
        """测试LLaMA 7B训练时间估算"""
        from src.algorithms.flops_calculator import (
            calculate_flops_transformer,
            Precision,
        )

        flops_result = calculate_flops_transformer(
            parameters_billion=7.0, num_tokens=1e12, precision=Precision.BF16
        )

        result = estimate_llm_training_time(
            total_flops=flops_result["total_flops"],
            gpu_tflops=165.0,  # RTX 5090 FP16
            num_gpus=8,
            precision=Precision.BF16,
            bandwidth_gbps=128.0,  # PCIe 5.0
        )

        assert result["hours"] > 0
        assert result["days"] > 0


class TestTrainingTimeAccuracy:
    """测试训练时间估算准确性"""

    def test_h100_llama70b_training_accuracy(self):
        """验证H100训练LLaMA 70B的时间估算准确性

        根据公开数据，使用1024张H100训练LLaMA 70B约需21天。

        允许误差：< 30%（实际训练受多种因素影响）
        """
        from src.algorithms.flops_calculator import (
            calculate_flops_transformer,
            Precision,
        )

        flops_result = calculate_flops_transformer(
            parameters_billion=70.0, num_tokens=2e12, precision=Precision.BF16
        )

        result = estimate_llm_training_time(
            total_flops=flops_result["total_flops"],
            gpu_tflops=1980.0,  # H100
            num_gpus=1024,
            precision=Precision.BF16,
            bandwidth_gbps=900.0,  # NVLink
        )

        # 理论值：21天
        theoretical_days = 21.0

        # 计算误差
        error_ratio = abs(result["days"] - theoretical_days) / theoretical_days

        # 验证误差 < 30%
        assert error_ratio < 0.3, f"训练时间估算误差: {error_ratio * 100:.2f}%"

    def test_a100_llama7b_training_accuracy(self):
        """验证A100训练LLaMA 7B的时间估算准确性

        根据公开数据，使用64张A100训练LLaMA 7B约需14-21天。

        允许误差：< 30%
        """
        from src.algorithms.flops_calculator import (
            calculate_flops_transformer,
            Precision,
        )

        flops_result = calculate_flops_transformer(
            parameters_billion=7.0, num_tokens=1e12, precision=Precision.BF16
        )

        result = estimate_llm_training_time(
            total_flops=flops_result["total_flops"],
            gpu_tflops=624.0,  # A100
            num_gpus=64,
            precision=Precision.BF16,
            bandwidth_gbps=600.0,  # NVLink 3.0
        )

        # 理论值：14-21天，取中间值17.5天
        theoretical_days = 17.5

        # 计算误差
        error_ratio = abs(result["days"] - theoretical_days) / theoretical_days

        # 验证误差 < 30%
        assert error_ratio < 0.3, f"训练时间估算误差: {error_ratio * 100:.2f}%"


class TestRealWorldScenarios:
    """测试真实场景"""

    def test_rtx4090_training_small_model(self):
        """测试RTX 4090训练小模型"""
        from src.algorithms.flops_calculator import (
            calculate_flops_transformer,
            Precision,
        )

        flops_result = calculate_flops_transformer(
            parameters_billion=1.0, num_tokens=1e11, precision=Precision.FP16
        )

        result = calculate_training_time(
            total_flops=flops_result["total_flops"],
            gpu_tflops=330.2,  # RTX 4090 FP16
            num_gpus=1,
            model_type=ModelType.LLM,
            precision=Precision.FP16,
            utilization_level="low",  # 单卡效率低
            communication_overhead_ratio=0.0,
        )

        assert result["hours"] > 0
        assert result["hours"] < 365 * 24  # 不应该超过1年

    def test_multi_node_training(self):
        """测试多节点训练"""
        from src.algorithms.flops_calculator import (
            calculate_flops_transformer,
            Precision,
        )

        flops_result = calculate_flops_transformer(
            parameters_billion=70.0, num_tokens=2e12, precision=Precision.BF16
        )

        # 8节点 × 8 GPU = 64 GPU
        result = estimate_parallel_training_time(
            total_flops=flops_result["total_flops"],
            gpu_tflops=1980.0,  # H100
            num_gpus=64,
            strategy=ParallelStrategy.HYBRID,  # 混合并行
            interconnect_bandwidth_gbps=200.0,  # InfiniBand HDR (跨节点)
            model_parameters_billion=70.0,
        )

        assert result["hours"] > 0
        # 多节点通信开销更大
        assert result["communication_overhead_ratio"] > 0
