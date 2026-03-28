"""显存估算算法单元测试

测试模型参数、梯度、优化器状态和激活值的显存计算。
"""

import pytest
from src.algorithms.memory_calculator import (
    calculate_parameter_memory,
    calculate_gradient_memory,
    calculate_optimizer_memory,
    calculate_activation_memory,
    calculate_total_memory,
    estimate_max_batch_size,
    check_memory_feasibility,
    OptimizerType,
    Precision,
    MemoryOptimization,
)


class TestParameterMemory:
    """测试参数显存计算"""

    def test_parameter_memory_fp16(self):
        """测试FP16精度参数显存"""
        memory_gb = calculate_parameter_memory(
            parameters_billion=7.0, precision=Precision.FP16
        )

        # 7B参数 × 2 bytes = 14 GB
        expected = 7.0 * 1e9 * 2 / (1024**3)
        assert abs(memory_gb - expected) < 0.1

    def test_parameter_memory_fp32(self):
        """测试FP32精度参数显存"""
        memory_gb = calculate_parameter_memory(
            parameters_billion=7.0, precision=Precision.FP32
        )

        # 7B参数 × 4 bytes = 28 GB
        expected = 7.0 * 1e9 * 4 / (1024**3)
        assert abs(memory_gb - expected) < 0.1

    def test_parameter_memory_llama70b(self):
        """测试LLaMA 70B模型参数显存（FP16）"""
        memory_gb = calculate_parameter_memory(
            parameters_billion=70.0, precision=Precision.FP16
        )

        # 70B参数 × 2 bytes = 140 GB
        expected = 70.0 * 1e9 * 2 / (1024**3)
        assert abs(memory_gb - expected) < 1.0

    def test_parameter_memory_different_precisions(self):
        """测试不同精度的参数显存"""
        params = 7.0

        # FP16和BF16应该相同
        mem_fp16 = calculate_parameter_memory(params, Precision.FP16)
        mem_bf16 = calculate_parameter_memory(params, Precision.BF16)
        assert abs(mem_fp16 - mem_bf16) < 0.01

        # FP32应该是FP16的2倍
        mem_fp32 = calculate_parameter_memory(params, Precision.FP32)
        assert abs(mem_fp32 - 2 * mem_fp16) < 0.01

        # FP8应该是FP16的0.5倍
        mem_fp8 = calculate_parameter_memory(params, Precision.FP8)
        assert abs(mem_fp8 - 0.5 * mem_fp16) < 0.01


class TestGradientMemory:
    """测试梯度显存计算"""

    def test_gradient_memory_fp16(self):
        """测试FP16精度梯度显存"""
        memory_gb = calculate_gradient_memory(
            parameters_billion=7.0, precision=Precision.FP16
        )

        # 梯度与参数精度相同
        expected = 7.0 * 1e9 * 2 / (1024**3)
        assert abs(memory_gb - expected) < 0.1

    def test_gradient_memory_fp32(self):
        """测试FP32精度梯度显存（混合精度训练）"""
        memory_gb = calculate_gradient_memory(
            parameters_billion=7.0, precision=Precision.FP32
        )

        # FP32梯度
        expected = 7.0 * 1e9 * 4 / (1024**3)
        assert abs(memory_gb - expected) < 0.1


class TestOptimizerMemory:
    """测试优化器状态显存计算"""

    def test_optimizer_memory_adamw_fp16(self):
        """测试AdamW优化器状态显存（FP16参数 + FP32优化器）"""
        memory_gb = calculate_optimizer_memory(
            parameters_billion=7.0,
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
        )

        # AdamW: 2倍优化器状态（一阶矩 + 二阶矩）= 2 × 7B × 4 bytes = 56 GB
        expected = 7.0 * 1e9 * 2 * 4 / (1024**3)
        assert abs(memory_gb - expected) < 1.0

    def test_optimizer_memory_sgd(self):
        """测试SGD优化器状态显存"""
        memory_gb = calculate_optimizer_memory(
            parameters_billion=7.0,
            optimizer=OptimizerType.SGD,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
        )

        # SGD: 1倍动量状态 = 1 × 7B × 4 bytes = 28 GB
        expected = 7.0 * 1e9 * 1 * 4 / (1024**3)
        assert abs(memory_gb - expected) < 0.1

    def test_optimizer_memory_adam(self):
        """测试Adam优化器状态显存"""
        memory_gb = calculate_optimizer_memory(
            parameters_billion=70.0,
            optimizer=OptimizerType.ADAM,
            param_precision=Precision.BF16,
            optimizer_precision=Precision.FP32,
        )

        # Adam: 2倍优化器状态 = 2 × 70B × 4 bytes = 560 GB
        expected = 70.0 * 1e9 * 2 * 4 / (1024**3)
        assert abs(memory_gb - expected) < 5.0


class TestActivationMemory:
    """测试激活值显存计算"""

    def test_activation_memory_basic(self):
        """测试基础激活值计算"""
        memory_gb = calculate_activation_memory(
            parameters_billion=7.0,
            batch_size=1,
            sequence_length=2048,
            hidden_size=4096,
            num_layers=32,
            precision=Precision.FP16,
        )

        # 激活值计算：batch × seq × hidden × layers × 2 (FP16) / 1024^3
        # 简化估算
        assert memory_gb > 0
        assert memory_gb < 100.0  # 应该在合理范围内

    def test_activation_memory_llama70b(self):
        """测试LLaMA 70B模型激活值"""
        memory_gb = calculate_activation_memory(
            parameters_billion=70.0,
            batch_size=1,
            sequence_length=2048,
            hidden_size=8192,
            num_layers=80,
            precision=Precision.BF16,
        )

        # 激活值应该在合理范围内（通常几十GB）
        assert memory_gb > 0
        assert memory_gb < 200.0

    def test_activation_memory_batch_size_effect(self):
        """测试批次大小对激活值的影响"""
        batch_size_1 = calculate_activation_memory(
            parameters_billion=7.0,
            batch_size=1,
            sequence_length=2048,
            hidden_size=4096,
            num_layers=32,
            precision=Precision.FP16,
        )

        batch_size_4 = calculate_activation_memory(
            parameters_billion=7.0,
            batch_size=4,
            sequence_length=2048,
            hidden_size=4096,
            num_layers=32,
            precision=Precision.FP16,
        )

        # 批次大小4倍，激活值应该约4倍
        assert abs(batch_size_4 - 4 * batch_size_1) < 0.1 * batch_size_4


class TestTotalMemory:
    """测试总显存计算"""

    def test_total_memory_llama7b_adamw_fp16(self):
        """测试LLaMA 7B模型总显存（AdamW + FP16）"""
        result = calculate_total_memory(
            parameters_billion=7.0,
            batch_size=1,
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
            sequence_length=2048,
            hidden_size=4096,
            num_layers=32,
        )

        # 验证各部分显存（实际返回格式）
        breakdown = result["breakdown"]
        assert breakdown["parameters_gb"] > 0
        assert breakdown["gradients_gb"] > 0
        assert breakdown["optimizer_gb"] > 0
        assert breakdown["activations_gb"] > 0
        assert result["total_memory_gb"] > 0

        # 总显存应该 >= 各部分之和
        assert result["total_memory_gb"] >= (
            breakdown["parameters_gb"]
            + breakdown["gradients_gb"]
            + breakdown["optimizer_gb"]
            + breakdown["activations_gb"]
        )

    def test_total_memory_llama70b_adamw_bf16(self):
        """测试LLaMA 70B模型总显存（AdamW + BF16）"""
        result = calculate_total_memory(
            parameters_billion=70.0,
            batch_size=1,
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.BF16,
            optimizer_precision=Precision.FP32,
            sequence_length=2048,
            hidden_size=8192,
            num_layers=80,
        )

        # 总显存应该在合理范围内（约800-900GB）
        # 参数(140GB) + 梯度(140GB) + 优化器(560GB) + 激活值(~3GB) + 开销
        assert result["total_memory_gb"] > 700.0
        assert result["total_memory_gb"] < 1000.0

    def test_total_memory_with_optimization(self):
        """测试带优化的显存计算"""
        result_none = calculate_total_memory(
            parameters_billion=7.0,
            batch_size=1,
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
            sequence_length=2048,
            hidden_size=4096,
            num_layers=32,
            optimization=None,
        )

        result_zero2 = calculate_total_memory(
            parameters_billion=7.0,
            batch_size=1,
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
            sequence_length=2048,
            hidden_size=4096,
            num_layers=32,
            optimization=MemoryOptimization.ZERO2,
        )

        # ZeRO-2应该减少显存
        assert result_zero2["total_memory_gb"] < result_none["total_memory_gb"]


class TestMaxBatchSize:
    """测试最大批次大小估算"""

    def test_estimate_max_batch_size(self):
        """测试最大批次大小估算"""
        result = estimate_max_batch_size(
            available_memory_gb=100.0,  # 7B模型需要约84GB固定显存，100GB才够
            parameters_billion=7.0,
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
            sequence_length=2048,
            hidden_size=4096,
            num_layers=32,
        )

        # 应该返回正整数
        assert result["max_batch_size"] > 0
        assert isinstance(result["max_batch_size"], int)


class TestMemoryFeasibility:
    """测试显存可行性检查"""

    def test_memory_feasibility_success(self):
        """测试显存充足情况"""
        result = check_memory_feasibility(
            parameters_billion=7.0,
            batch_size=1,
            gpu_memory_gb=100.0,  # 7B模型需要约92GB，100GB足够
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
            sequence_length=2048,
            hidden_size=4096,
            num_layers=32,
        )

        assert result["feasible"] is True

    def test_memory_feasibility_failure(self):
        """测试显存不足情况"""
        result = check_memory_feasibility(
            parameters_billion=70.0,
            batch_size=1,
            gpu_memory_gb=24.0,  # 显存不足
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
            sequence_length=2048,
            hidden_size=8192,
            num_layers=80,
        )

        assert result["feasible"] is False

    def test_memory_feasibility_critical(self):
        """测试临界情况（刚好满足）"""
        result = check_memory_feasibility(
            parameters_billion=1.0,  # 1B模型
            batch_size=1,
            gpu_memory_gb=28.0,  # 刚好够1B模型
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
            sequence_length=2048,
            hidden_size=2048,  # 更小的hidden_size
            num_layers=24,  # 更少的层数
        )

        # 临界情况应该可行
        assert result["feasible"] is True


class TestMemoryAccuracy:
    """测试显存估算准确性"""

    def test_llama70b_memory_accuracy(self):
        """验证LLaMA 70B模型显存估算准确性

        根据LLaMA论文和实际训练经验：
        - 参数（FP16）：70B × 2 bytes = 140 GB
        - 梯度（FP16）：70B × 2 bytes = 140 GB
        - 优化器（AdamW FP32）：70B × 8 bytes = 560 GB
        - 激活值：约30-50 GB

        总计：约870-900 GB

        允许误差：< 10%
        """
        result = calculate_total_memory(
            parameters_billion=70.0,
            batch_size=1,
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
            sequence_length=2048,
            hidden_size=8192,
            num_layers=80,
        )

        # 理论值（参数 + 梯度 + 优化器）
        theoretical = (70.0 * 1e9 * (2 + 2 + 8)) / (1024**3)

        # 计算误差（不包括激活值）
        breakdown = result["breakdown"]
        base_memory = (
            breakdown["parameters_gb"]
            + breakdown["gradients_gb"]
            + breakdown["optimizer_gb"]
        )
        error_ratio = abs(base_memory - theoretical) / theoretical

        # 验证误差 < 10%
        assert error_ratio < 0.1, f"显存计算误差: {error_ratio * 100:.2f}%"

    def test_llama7b_memory_accuracy(self):
        """验证LLaMA 7B模型显存估算准确性

        - 参数（FP16）：7B × 2 bytes = 14 GB
        - 梯度（FP16）：7B × 2 bytes = 14 GB
        - 优化器（AdamW FP32）：7B × 8 bytes = 56 GB

        总计：约84 GB（不包括激活值）
        """
        result = calculate_total_memory(
            parameters_billion=7.0,
            batch_size=1,
            optimizer=OptimizerType.ADAMW,
            param_precision=Precision.FP16,
            optimizer_precision=Precision.FP32,
            sequence_length=2048,
            hidden_size=4096,
            num_layers=32,
        )

        # 理论值
        theoretical = (7.0 * 1e9 * (2 + 2 + 8)) / (1024**3)

        # 计算误差
        breakdown = result["breakdown"]
        base_memory = (
            breakdown["parameters_gb"]
            + breakdown["gradients_gb"]
            + breakdown["optimizer_gb"]
        )
        error_ratio = abs(base_memory - theoretical) / theoretical

        # 验证误差 < 10%
        assert error_ratio < 0.1, f"显存计算误差: {error_ratio * 100:.2f}%"
