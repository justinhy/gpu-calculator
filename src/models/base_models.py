"""基础模型数据

包含一些流行模型的配置数据。
"""

from typing import Dict, Any


# 基础模型数据
BASE_MODELS: Dict[str, Dict[str, Any]] = {
    "llama2_7b": {
        "model_id": "llama2_7b",
        "name": "LLaMA 2 7B",
        "name_en": "LLaMA 2 7B",
        "alias": ["Llama-2-7b", "Llama2-7b"],
        "family": "llama",
        "model_type": "llm",
        "architecture": "Transformer",
        "parameters_billion": 7.0,
        "hyperparameters": {
            "num_layers": 32,
            "hidden_size": 4096,
            "num_attention_heads": 32,
            "intermediate_size": 11008,
            "vocab_size": 32000,
            "max_position_embeddings": 4096,
        },
        "performance": {
            "flops_per_forward": 14e12,  # 近似值
            "parameters_billion": 7.0,
            "training_flops_total": None,
        },
        "training_config": {
            "batch_size": 512,
            "learning_rate": 3e-4,
            "num_epochs": None,
            "optimizer": "AdamW",
            "warmup_steps": 2000,
        },
        "resource_requirements": {
            "recommended_gpu_memory_gb": 24.0,
            "minimum_gpu_memory_gb": 16.0,
            "recommended_tflops": 100.0,
            "minimum_tflops": 50.0,
        },
        "external_ids": {
            "huggingface": "meta-llama/Llama-2-7b-hf",
            "github": "facebookresearch/llama",
        },
        "data_sources": [
            {
                "type": "huggingface",
                "name": "Llama 2 7B Hugging Face",
                "url": "https://huggingface.co/meta-llama/Llama-2-7b-hf",
                "access_date": "2025-01-18",
                "reliability": "high",
                "notes": "官方发布，权威可信",
            }
        ],
        "metadata": {
            "released_date": "2023-07-18",
            "publisher": "Meta AI",
            "license": "Llama 2 Community License",
            "tags": ["LLM", "Open Source", "7B"],
            "applications": ["文本生成", "对话", "问答"],
            "languages": ["中文", "英文"],
            "notes": "Meta发布的开源LLaMA 2 7B模型",
        },
        "version": "1.0",
    },
    "llama2_13b": {
        "model_id": "llama2_13b",
        "name": "LLaMA 2 13B",
        "name_en": "LLaMA 2 13B",
        "alias": ["Llama-2-13b", "Llama2-13b"],
        "family": "llama",
        "model_type": "llm",
        "architecture": "Transformer",
        "parameters_billion": 13.0,
        "hyperparameters": {
            "num_layers": 40,
            "hidden_size": 5120,
            "num_attention_heads": 40,
            "intermediate_size": 13696,
            "vocab_size": 32000,
            "max_position_embeddings": 4096,
        },
        "performance": {"flops_per_forward": 26e12, "parameters_billion": 13.0},
        "training_config": {
            "batch_size": 256,
            "learning_rate": 3e-4,
            "optimizer": "AdamW",
        },
        "resource_requirements": {
            "recommended_gpu_memory_gb": 48.0,
            "minimum_gpu_memory_gb": 32.0,
            "recommended_tflops": 150.0,
            "minimum_tflops": 80.0,
        },
        "external_ids": {"huggingface": "meta-llama/Llama-2-13b-hf"},
        "data_sources": [
            {
                "type": "huggingface",
                "name": "Llama 2 13B Hugging Face",
                "url": "https://huggingface.co/meta-llama/Llama-2-13b-hf",
                "access_date": "2025-01-18",
                "reliability": "high",
            }
        ],
        "metadata": {
            "released_date": "2023-07-18",
            "publisher": "Meta AI",
            "license": "Llama 2 Community License",
            "tags": ["LLM", "Open Source", "13B"],
            "applications": ["文本生成", "对话", "问答"],
            "languages": ["中文", "英文"],
            "notes": "Meta发布的开源LLaMA 2 13B模型",
        },
        "version": "1.0",
    },
    "llama2_70b": {
        "model_id": "llama2_70b",
        "name": "LLaMA 2 70B",
        "name_en": "LLaMA 2 70B",
        "alias": ["Llama-2-70b", "Llama2-70b"],
        "family": "llama",
        "model_type": "llm",
        "architecture": "Transformer",
        "parameters_billion": 70.0,
        "hyperparameters": {
            "num_layers": 80,
            "hidden_size": 8192,
            "num_attention_heads": 64,
            "intermediate_size": 22016,
            "vocab_size": 32000,
            "max_position_embeddings": 4096,
        },
        "performance": {"flops_per_forward": 140e12, "parameters_billion": 70.0},
        "training_config": {
            "batch_size": 128,
            "learning_rate": 3e-4,
            "optimizer": "AdamW",
        },
        "resource_requirements": {
            "recommended_gpu_memory_gb": 141.0,
            "minimum_gpu_memory_gb": 80.0,
            "recommended_tflops": 600.0,
            "minimum_tflops": 300.0,
        },
        "external_ids": {"huggingface": "meta-llama/Llama-2-70b-hf"},
        "data_sources": [
            {
                "type": "huggingface",
                "name": "Llama 2 70B Hugging Face",
                "url": "https://huggingface.co/meta-llama/Llama-2-70b-hf",
                "access_date": "2025-01-18",
                "reliability": "high",
            }
        ],
        "metadata": {
            "released_date": "2023-07-18",
            "publisher": "Meta AI",
            "license": "Llama 2 Community License",
            "tags": ["LLM", "Open Source", "70B"],
            "applications": ["文本生成", "对话", "问答"],
            "languages": ["中文", "英文"],
            "notes": "Meta发布的开源LLaMA 2 70B模型",
        },
        "version": "1.0",
    },
    "gpt3_175b": {
        "model_id": "gpt3_175b",
        "name": "GPT-3 175B",
        "name_en": "GPT-3 175B",
        "alias": ["GPT-3", "GPT3-175b"],
        "family": "gpt",
        "model_type": "llm",
        "architecture": "Transformer",
        "parameters_billion": 175.0,
        "hyperparameters": {
            "num_layers": 96,
            "hidden_size": 12288,
            "num_attention_heads": 96,
            "intermediate_size": 49152,
            "vocab_size": 50257,
            "max_position_embeddings": 2048,
        },
        "performance": {"flops_per_forward": 350e12, "parameters_billion": 175.0},
        "training_config": {
            "batch_size": 1536,
            "learning_rate": 6e-5,
            "optimizer": "Adam",
        },
        "resource_requirements": {
            "recommended_gpu_memory_gb": None,
            "minimum_gpu_memory_gb": 350.0,
            "recommended_tflops": 1200.0,
            "minimum_tflops": 600.0,
        },
        "external_ids": {"github": "openai/gpt-3"},
        "data_sources": [
            {
                "type": "official_paper",
                "name": "Language Models are Few-Shot Learners (GPT-3 Paper)",
                "url": "https://arxiv.org/abs/2005.14165",
                "access_date": "2025-01-18",
                "reliability": "high",
            }
        ],
        "metadata": {
            "released_date": "2020-05-28",
            "publisher": "OpenAI",
            "license": "Custom License",
            "tags": ["LLM", "175B"],
            "applications": ["文本生成", "代码生成", "翻译"],
            "languages": ["英文"],
            "notes": "OpenAI发布的GPT-3 175B模型",
        },
        "version": "1.0",
    },
    "qwen14b": {
        "model_id": "qwen14b",
        "name": "通义千问 Qwen 14B",
        "name_en": "Qwen 14B",
        "alias": ["Qwen-14B", "Qwen14b"],
        "family": "qwen",
        "model_type": "llm",
        "architecture": "Transformer",
        "parameters_billion": 14.0,
        "hyperparameters": {
            "num_layers": 40,
            "hidden_size": 5120,
            "num_attention_heads": 40,
            "intermediate_size": 13696,
            "vocab_size": 151936,
            "max_position_embeddings": 32768,
        },
        "performance": {"flops_per_forward": 28e12, "parameters_billion": 14.0},
        "training_config": {
            "batch_size": 256,
            "learning_rate": 2e-4,
            "optimizer": "AdamW",
        },
        "resource_requirements": {
            "recommended_gpu_memory_gb": 48.0,
            "minimum_gpu_memory_gb": 32.0,
            "recommended_tflops": 150.0,
            "minimum_tflops": 80.0,
        },
        "external_ids": {
            "huggingface": "Qwen/Qwen-14B-Chat",
            "modelscope": "qwen/Qwen-14B-Chat",
        },
        "data_sources": [
            {
                "type": "modelscope",
                "name": "Qwen 14B 魔搭社区",
                "url": "https://modelscope.cn/models/qwen/Qwen-14B-Chat",
                "access_date": "2025-01-18",
                "reliability": "high",
            }
        ],
        "metadata": {
            "released_date": "2023-10-25",
            "publisher": "阿里巴巴",
            "license": "Tongyi Qianwen License",
            "tags": ["LLM", "Open Source", "14B", "中文"],
            "applications": ["文本生成", "对话", "问答"],
            "languages": ["中文", "英文"],
            "notes": "阿里巴巴通义千问14B模型",
        },
        "version": "1.0",
    },
    "qwen72b": {
        "model_id": "qwen72b",
        "name": "通义千问 Qwen 72B",
        "name_en": "Qwen 72B",
        "alias": ["Qwen-72B", "Qwen72b"],
        "family": "qwen",
        "model_type": "llm",
        "architecture": "Transformer",
        "parameters_billion": 72.0,
        "hyperparameters": {
            "num_layers": 80,
            "hidden_size": 8192,
            "num_attention_heads": 64,
            "intermediate_size": 22016,
            "vocab_size": 151936,
            "max_position_embeddings": 32768,
        },
        "performance": {"flops_per_forward": 144e12, "parameters_billion": 72.0},
        "training_config": {
            "batch_size": 128,
            "learning_rate": 2e-4,
            "optimizer": "AdamW",
        },
        "resource_requirements": {
            "recommended_gpu_memory_gb": 141.0,
            "minimum_gpu_memory_gb": 80.0,
            "recommended_tflops": 600.0,
            "minimum_tflops": 300.0,
        },
        "external_ids": {
            "huggingface": "Qwen/Qwen-72B-Chat",
            "modelscope": "qwen/Qwen-72B-Chat",
        },
        "data_sources": [
            {
                "type": "modelscope",
                "name": "Qwen 72B 魔搭社区",
                "url": "https://modelscope.cn/models/qwen/Qwen-72B-Chat",
                "access_date": "2025-01-18",
                "reliability": "high",
            }
        ],
        "metadata": {
            "released_date": "2023-10-25",
            "publisher": "阿里巴巴",
            "license": "Tongyi Qianwen License",
            "tags": ["LLM", "Open Source", "72B", "中文"],
            "applications": ["文本生成", "对话", "问答"],
            "languages": ["中文", "英文"],
            "notes": "阿里巴巴通义千问72B模型",
        },
        "version": "1.0",
    },
    "chatglm3_6b": {
        "model_id": "chatglm3_6b",
        "name": "ChatGLM3 6B",
        "name_en": "ChatGLM3 6B",
        "alias": ["ChatGLM3-6b", "ChatGLM3-6B"],
        "family": "chatglm",
        "model_type": "llm",
        "architecture": "Transformer",
        "parameters_billion": 6.0,
        "hyperparameters": {
            "num_layers": 28,
            "hidden_size": 4096,
            "num_attention_heads": 32,
            "intermediate_size": 11008,
            "vocab_size": 65024,
            "max_position_embeddings": 8192,
        },
        "performance": {"flops_per_forward": 12e12, "parameters_billion": 6.0},
        "training_config": {
            "batch_size": 512,
            "learning_rate": 2.5e-4,
            "optimizer": "AdamW",
        },
        "resource_requirements": {
            "recommended_gpu_memory_gb": 24.0,
            "minimum_gpu_memory_gb": 16.0,
            "recommended_tflops": 100.0,
            "minimum_tflops": 50.0,
        },
        "external_ids": {
            "huggingface": "THUDM/chatglm3-6b",
            "modelscope": "ZhipuAI/chatglm3-6b",
        },
        "data_sources": [
            {
                "type": "huggingface",
                "name": "ChatGLM3 6B Hugging Face",
                "url": "https://huggingface.co/THUDM/chatglm3-6b",
                "access_date": "2025-01-18",
                "reliability": "high",
            }
        ],
        "metadata": {
            "released_date": "2023-10-27",
            "publisher": "智谱AI",
            "license": "Model License",
            "tags": ["LLM", "Open Source", "6B", "中文"],
            "applications": ["文本生成", "对话", "问答"],
            "languages": ["中文", "英文"],
            "notes": "智谱AI发布的ChatGLM3 6B模型",
        },
        "version": "1.0",
    },
    "stable_diffusion_xl": {
        "model_id": "stable_diffusion_xl",
        "name": "Stable Diffusion XL",
        "name_en": "Stable Diffusion XL",
        "alias": ["SDXL", "Stable-Diffusion-XL"],
        "family": "stable_diffusion",
        "model_type": "generative",
        "architecture": "UNet + VAE",
        "parameters_billion": 2.6,
        "hyperparameters": {
            "num_layers": None,  # 不适用
            "hidden_size": None,
            "num_attention_heads": None,
            "intermediate_size": None,
            "vocab_size": None,
            "max_position_embeddings": None,
        },
        "performance": {
            "flops_per_forward": None,  # 生成模型不适用
            "parameters_billion": 2.6,
        },
        "training_config": {
            "batch_size": 256,
            "learning_rate": 1e-4,
            "optimizer": "AdamW",
        },
        "resource_requirements": {
            "recommended_gpu_memory_gb": 24.0,
            "minimum_gpu_memory_gb": 16.0,
            "recommended_tflops": 100.0,
            "minimum_tflops": 50.0,
        },
        "external_ids": {"huggingface": "stabilityai/stable-diffusion-xl-base-1.0"},
        "data_sources": [
            {
                "type": "github",
                "name": "Stability AI GitHub Repository",
                "url": "https://github.com/Stability-AI/generative-models",
                "access_date": "2025-01-18",
                "reliability": "high",
            }
        ],
        "metadata": {
            "released_date": "2023-07-26",
            "publisher": "Stability AI",
            "license": "OpenRAIL-M",
            "tags": ["生成模型", "文本到图像", "2.6B"],
            "applications": ["文本到图像", "图像编辑"],
            "notes": "Stability AI发布的Stable Diffusion XL",
        },
        "version": "1.0",
    },
}


def get_base_models() -> Dict[str, Dict[str, Any]]:
    """获取所有基础模型"""
    return BASE_MODELS


def get_model_data(model_id: str) -> Optional[Dict[str, Any]]:
    """根据模型ID获取模型数据"""
    return BASE_MODELS.get(model_id)


def get_models_by_family(family: str) -> Dict[str, Dict[str, Any]]:
    """根据系列获取模型"""
    return {k: v for k, v in BASE_MODELS.items() if v.get("family") == family}


def get_models_by_parameter_range(
    min_billion: float, max_billion: float
) -> Dict[str, Dict[str, Any]]:
    """根据参数量范围获取模型"""
    return {
        k: v
        for k, v in BASE_MODELS.items()
        if min_billion <= v.get("parameters_billion", 0) <= max_billion
    }
