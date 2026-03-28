"""FLOPs计算算法单元测试

测试Transformer模型和通用模型的FLOPs计算。
"""

import pytest
from src.algorithms.flops_calculator import (
    calculate_flops_transformer,
    calculate_flops_general,
    calculate_flops_for_model,
    estimate_training_tokens,
    calculate_llama70b_flops,
    calculate_llama7b_flops,
    ModelType,
    Precision,
)


class TestFLOPsTransformer:
    """测试Transformer模型FLOPs计算"""

    def test_transformer_llama70b(self):
        """测试LLaMA 70B模型的FLOPs计算

        公式：总FLOPs = 6 × N × D
        N = 70B = 70 × 10^9
        D = 2T = 2 × 10^12
        预期：6 × 70 × 10^9 × 2 × 10^12 = 8.4 × 10^23
        """
        result = calculate_flops_transformer(
            parameters_billion=70.0,
            num_tokens=2_000_000_000_000,
            precision=Precision.FP16,
        )

        # 验证基础FLOPs
        expected_flops = 6 * 70e9 * 2e12
        assert result["total_flops"] == expected_flops
        assert result["actual_flops"] == expected_flops * 2.0  # FP16精度加速
        assert result["precision"] == Precision.FP16
        assert result["flops_multiplier"] == 2.0
        assert result["formula"] == "Total FLOPs = 6 × N × D"

    def test_transformer_llama7b(self):
        """测试LLaMA 7B模型的FLOPs计算"""
        result = calculate_flops_transformer(
            parameters_billion=7.0,
            num_tokens=1_000_000_000_000,
            precision=Precision.BF16,
        )

        # 验证基础FLOPs
        expected_flops = 6 * 7e9 * 1e12
        assert result["total_flops"] == expected_flops
        assert result["actual_flops"] == expected_flops * 2.0  # BF16精度加速
        assert result["precision"] == Precision.BF16

    def test_transformer_different_precisions(self):
        """测试不同精度的FLOPs计算"""
        params = {"parameters_billion": 70.0, "num_tokens": 1e12}

        # FP32
        result_fp32 = calculate_flops_transformer(**params, precision=Precision.FP32)
        assert result_fp32["flops_multiplier"] == 1.0

        # FP16
        result_fp16 = calculate_flops_transformer(**params, precision=Precision.FP16)
        assert result_fp16["flops_multiplier"] == 2.0

        # BF16
        result_bf16 = calculate_flops_transformer(**params, precision=Precision.BF16)
        assert result_bf16["flops_multiplier"] == 2.0

        # FP8
        result_fp8 = calculate_flops_transformer(**params, precision=Precision.FP8)
        assert result_fp8["flops_multiplier"] == 4.0

    def test_transformer_formula_consistency(self):
        """验证Transformer公式的正确性"""
        result = calculate_flops_transformer(
            parameters_billion=13.0, num_tokens=1.5e12, precision=Precision.FP32
        )

        # 手动计算
        n = 13e9
        d = 1.5e12
        expected = 6 * n * d

        assert abs(result["total_flops"] - expected) < 1e12  # 允许极小误差


class TestFLOPsGeneral:
    """测试通用模型FLOPs计算"""

    def test_general_model_basic(self):
        """测试通用模型基础计算

        公式：总FLOPs = FLOPs_per_forward × (1 + backward_ratio) × n_epochs × n_samples
        """
        result = calculate_flops_general(
            flops_per_forward=1e12,
            num_samples=1000,
            num_epochs=10,
            backward_ratio=2.0,
            precision=Precision.FP16,
        )

        # 验证计算结果
        flops_per_sample = 1e12 * (1 + 2.0)  # 前向 + 反向
        expected = flops_per_sample * 10 * 1000
        assert result["total_flops"] == expected
        assert result["actual_flops"] == expected * 2.0  # FP16加速

    def test_general_model_different_backward_ratio(self):
        """测试不同的反向传播倍数"""
        base_params = {
            "flops_per_forward": 1e12,
            "num_samples": 1000,
            "num_epochs": 1,
            "precision": Precision.FP32,
        }

        # backward_ratio = 2.0 (标准)
        result_2 = calculate_flops_general(**base_params, backward_ratio=2.0)
        expected_2 = 1e12 * 3.0 * 1000
        assert result_2["total_flops"] == expected_2

        # backward_ratio = 1.0 (简单模型)
        result_1 = calculate_flops_general(**base_params, backward_ratio=1.0)
        expected_1 = 1e12 * 2.0 * 1000
        assert result_1["total_flops"] == expected_1


class TestFLOPsForModel:
    """测试根据模型类型计算FLOPs"""

    def test_transformer_model(self):
        """测试Transformer模型类型"""
        model_params = {
            "parameters_billion": 7.0,
            "num_tokens": 1e12,
            "precision": "fp16",
        }

        result = calculate_flops_for_model(ModelType.TRANSFORMER, model_params)

        assert result["total_flops"] > 0
        assert result["precision"] == Precision.FP16
        assert result["formula"] == "Total FLOPs = 6 × N × D"

    def test_general_model(self):
        """测试通用模型类型"""
        model_params = {
            "flops_per_forward": 1e12,
            "num_samples": 1000,
            "num_epochs": 10,
            "backward_ratio": 2.0,
            "precision": "bf16",
        }

        result = calculate_flops_for_model(ModelType.GENERAL, model_params)

        assert result["total_flops"] > 0
        assert result["precision"] == Precision.BF16

    def test_missing_parameters_transformer(self):
        """测试Transformer模型缺少必要参数"""
        model_params = {"parameters_billion": 7.0}  # 缺少num_tokens

        with pytest.raises(ValueError, match="缺少必要参数"):
            calculate_flops_for_model(ModelType.TRANSFORMER, model_params)

    def test_missing_parameters_general(self):
        """测试通用模型缺少必要参数"""
        model_params = {"flops_per_forward": 1e12}  # 缺少num_samples

        with pytest.raises(ValueError, match="缺少必要参数"):
            calculate_flops_for_model(ModelType.GENERAL, model_params)

    def test_unsupported_model_type(self):
        """测试不支持的模型类型"""
        model_params = {"parameters_billion": 7.0, "num_tokens": 1e12}

        with pytest.raises(ValueError, match="暂不支持的模型类型"):
            calculate_flops_for_model(ModelType.CNN, model_params)


class TestTrainingTokens:
    """测试训练token数量估算"""

    def test_estimate_training_tokens_basic(self):
        """测试基础token数量估算"""
        tokens = estimate_training_tokens(
            dataset_size=1000, sequence_length=2048, num_epochs=1
        )

        expected = 1000 * 2048 * 1
        assert tokens == expected

    def test_estimate_training_tokens_with_epochs(self):
        """测试多轮训练"""
        tokens = estimate_training_tokens(
            dataset_size=500, sequence_length=4096, num_epochs=3
        )

        expected = 500 * 4096 * 3
        assert tokens == expected


class TestQuickCalculate:
    """测试快速计算函数"""

    def test_calculate_llama70b_flops(self):
        """测试LLaMA 70B快速计算"""
        result = calculate_llama70b_flops(
            num_tokens=2_000_000_000_000, precision=Precision.BF16
        )

        assert result["total_flops"] > 0
        assert result["precision"] == Precision.BF16

    def test_calculate_llama7b_flops(self):
        """测试LLaMA 7B快速计算"""
        result = calculate_llama7b_flops(
            num_tokens=1_000_000_000_000, precision=Precision.FP16
        )

        assert result["total_flops"] > 0
        assert result["precision"] == Precision.FP16


class TestFLOPsAccuracy:
    """测试FLOPs计算准确性"""

    def test_llama70b_flops_accuracy(self):
        """验证LLaMA 70B模型FLOPs计算准确性

        根据论文《Scaling Laws for Neural Language Models》，训练LLaMA 70B模型的FLOPs：
        - 参数量：70B
        - 训练token：约2T
        - 总FLOPs：约8.4 × 10^23

        允许误差：< 5%
        """
        result = calculate_flops_transformer(
            parameters_billion=70.0, num_tokens=2.0e12, precision=Precision.FP16
        )

        # 理论值
        theoretical_flops = 8.4e23

        # 计算误差
        error_ratio = abs(result["total_flops"] - theoretical_flops) / theoretical_flops

        # 验证误差 < 5%
        assert error_ratio < 0.05, f"FLOPs计算误差: {error_ratio * 100:.2f}%"

    def test_gpt3_175b_flops_accuracy(self):
        """验证GPT-3 175B模型FLOPs计算准确性

        根据论文《Language Models are Few-Shot Learners》：
        - 参数量：175B
        - 训练token：约300B
        - 总FLOPs：约3.64 × 10^23

        允许误差：< 5%
        """
        result = calculate_flops_transformer(
            parameters_billion=175.0, num_tokens=300e9, precision=Precision.FP16
        )

        # 理论值
        theoretical_flops = 6 * 175e9 * 300e9

        # 计算误差
        error_ratio = abs(result["total_flops"] - theoretical_flops) / theoretical_flops

        # 验证误差 < 5%
        assert error_ratio < 0.05, f"FLOPs计算误差: {error_ratio * 100:.2f}%"
