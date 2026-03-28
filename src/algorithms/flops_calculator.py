"""FLOPs计算算法模块

支持Transformer模型和通用模型的FLOPs计算。
"""

from typing import Dict, Any, Optional, Union
from core.types import ModelType, Precision
from core.constants import PRECISION_FLOPS_MULTIPLIER


def calculate_flops_transformer(
    parameters_billion: float, num_tokens: int, precision: Precision = Precision.FP16
) -> Dict[str, Any]:
    """计算Transformer模型的FLOPs

    公式：总FLOPs = 6 × N × D

    Args:
        parameters_billion: 模型参数量（单位：十亿，即10^9）
        num_tokens: 训练token数量
        precision: 计算精度

    Returns:
        包含FLOPs计算结果的字典
    """
    # 参数量转换为浮点数
    parameters = parameters_billion * 1e9

    # 基础FLOPs计算
    total_flops = 6 * parameters * num_tokens

    # 根据精度调整FLOPs（使用Tensor Core加速）
    flops_multiplier = PRECISION_FLOPS_MULTIPLIER.get(precision, 1.0)

    # 实际FLOPs（考虑精度加速）
    actual_flops = total_flops * flops_multiplier

    return {
        "total_flops": total_flops,
        "actual_flops": actual_flops,
        "precision": precision,
        "flops_multiplier": flops_multiplier,
        "formula": "Total FLOPs = 6 × N × D",
        "parameters": {
            "parameters_billion": parameters_billion,
            "num_tokens": num_tokens,
            "parameters": parameters,
        },
    }


def calculate_flops_general(
    flops_per_forward: float,
    num_samples: int,
    num_epochs: int = 1,
    backward_ratio: float = 2.0,
    precision: Precision = Precision.FP16,
) -> Dict[str, Any]:
    """计算通用模型的FLOPs

    公式：总FLOPs = FLOPs_per_forward × (1 + backward_ratio) × n_epochs × n_samples

    Args:
        flops_per_forward: 每个样本前向传播的FLOPs
        num_samples: 训练样本数量
        num_epochs: 训练轮数（默认1）
        backward_ratio: 反向传播倍数（默认2.0，即反向=2×前向）
        precision: 计算精度

    Returns:
        包含FLOPs计算结果的字典
    """
    # 每个样本的总FLOPs（前向 + 反向）
    flops_per_sample = flops_per_forward * (1 + backward_ratio)

    # 所有样本和轮数的总FLOPs
    total_flops = flops_per_sample * num_epochs * num_samples

    # 根据精度调整FLOPs
    flops_multiplier = PRECISION_FLOPS_MULTIPLIER.get(precision, 1.0)
    actual_flops = total_flops * flops_multiplier

    return {
        "total_flops": total_flops,
        "actual_flops": actual_flops,
        "precision": precision,
        "flops_multiplier": flops_multiplier,
        "formula": "Total FLOPs = FLOPs_per_forward × (1 + backward_ratio) × n_epochs × n_samples",
        "parameters": {
            "flops_per_forward": flops_per_forward,
            "num_samples": num_samples,
            "num_epochs": num_epochs,
            "backward_ratio": backward_ratio,
            "flops_per_sample": flops_per_sample,
        },
    }


def calculate_flops_for_model(
    model_type: ModelType, model_params: Dict[str, Any]
) -> Dict[str, Any]:
    """根据模型类型计算FLOPs

    Args:
        model_type: 模型类型
        model_params: 模型参数字典
            - 对于Transformer: parameters_billion, num_tokens, precision
            - 对于通用模型: flops_per_forward, num_samples, num_epochs, backward_ratio, precision

    Returns:
        包含FLOPs计算结果的字典

    Raises:
        ValueError: 如果模型类型不支持或缺少必要参数
    """
    if model_type == ModelType.TRANSFORMER:
        # 检查必要参数
        required_params = ["parameters_billion", "num_tokens"]
        for param in required_params:
            if param not in model_params:
                raise ValueError(f"Transformer模型缺少必要参数: {param}")

        precision = Precision(model_params.get("precision", "fp16"))

        return calculate_flops_transformer(
            parameters_billion=model_params["parameters_billion"],
            num_tokens=model_params["num_tokens"],
            precision=precision,
        )

    elif model_type == ModelType.GENERAL:
        # 检查必要参数
        required_params = ["flops_per_forward", "num_samples"]
        for param in required_params:
            if param not in model_params:
                raise ValueError(f"通用模型缺少必要参数: {param}")

        precision = Precision(model_params.get("precision", "fp16"))

        return calculate_flops_general(
            flops_per_forward=model_params["flops_per_forward"],
            num_samples=model_params["num_samples"],
            num_epochs=model_params.get("num_epochs", 1),
            backward_ratio=model_params.get("backward_ratio", 2.0),
            precision=precision,
        )

    else:
        # 其他模型类型暂不支持
        raise ValueError(f"暂不支持的模型类型: {model_type}")


def estimate_training_tokens(
    dataset_size: int, sequence_length: int = 2048, num_epochs: int = 1
) -> int:
    """估算训练token数量

    Args:
        dataset_size: 数据集大小（样本数）
        sequence_length: 序列长度（默认2048）
        num_epochs: 训练轮数

    Returns:
        训练token总数
    """
    return dataset_size * sequence_length * num_epochs


# 快速计算函数
def calculate_llama70b_flops(
    num_tokens: int = 2_000_000_000_000, precision: Precision = Precision.BF16
) -> Dict[str, Any]:
    """快速计算LLaMA 70B模型的FLOPs

    Args:
        num_tokens: 训练token数量（默认2万亿）
        precision: 计算精度（默认BF16）

    Returns:
        FLOPs计算结果
    """
    return calculate_flops_transformer(
        parameters_billion=70,
        num_tokens=num_tokens,
        precision=precision,
    )


def calculate_llama7b_flops(
    num_tokens: int = 1_000_000_000_000, precision: Precision = Precision.BF16
) -> Dict[str, Any]:
    """快速计算LLaMA 7B模型的FLOPs

    Args:
        num_tokens: 训练token数量（默认1万亿）
        precision: 计算精度（默认BF16）

    Returns:
        FLOPs计算结果
    """
    return calculate_flops_transformer(
        parameters_billion=7,
        num_tokens=num_tokens,
        precision=precision,
    )
