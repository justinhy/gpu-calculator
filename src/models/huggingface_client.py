"""Hugging Face API客户端

提供Hugging Face模型搜索和参数提取功能。
"""

import requests
from typing import Dict, List, Optional, Any
from datetime import datetime


class HuggingFaceClient:
    """Hugging Face API客户端"""

    BASE_URL = "https://huggingface.co/api"

    def __init__(self, api_token: Optional[str] = None):
        """
        初始化Hugging Face客户端

        Args:
            api_token: Hugging Face API令牌（可选）
        """
        self.api_token = api_token
        self.headers = {}
        if api_token:
            self.headers["Authorization"] = f"Bearer {api_token}"

    def search_models(
        self,
        query: str,
        limit: int = 10,
        model_type: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        搜索模型

        Args:
            query: 搜索关键词
            limit: 返回结果数量
            model_type: 模型类型（如"transformers", "diffusers"）

        Returns:
            模型列表
        """
        url = f"{self.BASE_URL}/models"
        params = {
            "search": query,
            "limit": limit,
        }

        if model_type:
            params["library"] = model_type

        try:
            response = requests.get(
                url, params=params, headers=self.headers, timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"搜索模型失败: {e}")
            return []

    def get_model_info(self, model_id: str) -> Optional[Dict[str, Any]]:
        """
        获取模型详细信息

        Args:
            model_id: 模型ID（如"meta-llama/Llama-2-7b"）

        Returns:
            模型详细信息
        """
        url = f"{self.BASE_URL}/models/{model_id}"

        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"获取模型信息失败: {e}")
            return None

    def extract_model_params(self, model_id: str) -> Optional[Dict[str, Any]]:
        """
        提取模型参数

        Args:
            model_id: 模型ID

        Returns:
            模型参数字典
        """
        model_info = self.get_model_info(model_id)
        if not model_info:
            return None

        # 尝试从model card中提取参数
        params = {
            "model_id": model_id,
            "name": model_info.get("modelId", model_id),
            "family": self._extract_family(model_id),
            "parameters_billion": self._extract_params_from_card(model_info),
            "architecture": self._extract_architecture(model_info),
            "tags": model_info.get("tags", []),
            "downloads": model_info.get("downloads", 0),
            "likes": model_info.get("likes", 0),
            "last_modified": model_info.get("lastModified", ""),
        }

        # 获取模型配置文件
        config = self._get_model_config(model_id)
        if config:
            params.update(
                {
                    "hidden_size": config.get("hidden_size"),
                    "num_layers": config.get("num_hidden_layers"),
                    "num_attention_heads": config.get("num_attention_heads"),
                    "vocab_size": config.get("vocab_size"),
                    "max_position_embeddings": config.get("max_position_embeddings"),
                }
            )

        return params

    def _extract_family(self, model_id: str) -> str:
        """从模型ID提取模型系列"""
        model_id_lower = model_id.lower()

        if "llama" in model_id_lower:
            return "llama"
        elif "gpt" in model_id_lower:
            return "gpt"
        elif "qwen" in model_id_lower or "tongyi" in model_id_lower:
            return "qwen"
        elif "chatglm" in model_id_lower:
            return "chatglm"
        elif "baichuan" in model_id_lower:
            return "baichuan"
        elif "falcon" in model_id_lower:
            return "falcon"
        elif "mistral" in model_id_lower:
            return "mistral"
        else:
            return "other"

    def _extract_params_from_card(self, model_info: Dict[str, Any]) -> Optional[float]:
        """从模型卡片提取参数量"""
        model_card = model_info.get("cardData", {})
        text = str(model_card)

        # 搜索常见的参数量表述
        import re

        # 匹配 "70B", "7B", "70 billion", "7 billion"
        patterns = [
            r"(\d+(?:\.\d+)?)\s*(?:billion|b)\s*parameters?",
            r"(\d+(?:\.\d+)?)\s*parameters?\s*(?:billion|b)",
            r"(\d+(?:\.\d+)?)B",
        ]

        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return float(matches[0])

        return None

    def _extract_architecture(self, model_info: Dict[str, Any]) -> Optional[str]:
        """提取模型架构"""
        tags = model_info.get("tags", [])

        for tag in tags:
            if "transformers" in tag.lower():
                return "transformer"
            elif "diffusion" in tag.lower():
                return "diffusion"

        return None

    def _get_model_config(self, model_id: str) -> Optional[Dict[str, Any]]:
        """获取模型配置文件"""
        config_url = f"https://huggingface.co/{model_id}/raw/main/config.json"

        try:
            response = requests.get(config_url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                return response.json()
        except requests.RequestException:
            pass

        return None

    def get_popular_models(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        获取热门模型

        Args:
            limit: 返回数量

        Returns:
            热门模型列表
        """
        return self.search_models(query="", limit=limit)


# 预定义的Hugging Face热门模型映射
POPULAR_MODELS = {
    "llama2_7b": {
        "model_id": "meta-llama/Llama-2-7b-hf",
        "name": "Llama 2 7B",
        "family": "llama",
        "parameters_billion": 7.0,
        "source": "huggingface",
    },
    "llama2_13b": {
        "model_id": "meta-llama/Llama-2-13b-hf",
        "name": "Llama 2 13B",
        "family": "llama",
        "parameters_billion": 13.0,
        "source": "huggingface",
    },
    "llama2_70b": {
        "model_id": "meta-llama/Llama-2-70b-hf",
        "name": "Llama 2 70B",
        "family": "llama",
        "parameters_billion": 70.0,
        "source": "huggingface",
    },
    "qwen_7b": {
        "model_id": "Qwen/Qwen-7B",
        "name": "Qwen 7B",
        "family": "qwen",
        "parameters_billion": 7.0,
        "source": "huggingface",
    },
    "qwen_14b": {
        "model_id": "Qwen/Qwen-14B",
        "name": "Qwen 14B",
        "family": "qwen",
        "parameters_billion": 14.0,
        "source": "huggingface",
    },
    "qwen_72b": {
        "model_id": "Qwen/Qwen-72B-Chat",
        "name": "Qwen 72B",
        "family": "qwen",
        "parameters_billion": 72.0,
        "source": "huggingface",
    },
    "chatglm_6b": {
        "model_id": "THUDM/chatglm-6b",
        "name": "ChatGLM-6B",
        "family": "chatglm",
        "parameters_billion": 6.0,
        "source": "huggingface",
    },
    "chatglm_12b": {
        "model_id": "THUDM/chatglm2-12b",
        "name": "ChatGLM-12B",
        "family": "chatglm",
        "parameters_billion": 12.0,
        "source": "huggingface",
    },
}


def search_huggingface_models(
    query: str,
    limit: int = 10,
    api_token: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    搜索Hugging Face模型（简化接口）

    Args:
        query: 搜索关键词
        limit: 返回结果数量
        api_token: API令牌

    Returns:
        模型列表
    """
    client = HuggingFaceClient(api_token)
    results = client.search_models(query, limit=limit)

    # 格式化结果
    formatted = []
    for model in results:
        formatted.append(
            {
                "model_id": model.get("modelId"),
                "name": model.get("modelId", "").split("/")[-1],
                "author": model.get("author", ""),
                "downloads": model.get("downloads", 0),
                "likes": model.get("likes", 0),
                "tags": model.get("tags", []),
                "last_modified": model.get("lastModified", ""),
            }
        )

    return formatted


def get_huggingface_model(
    model_id: str, api_token: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    获取Hugging Face模型详细信息（简化接口）

    Args:
        model_id: 模型ID
        api_token: API令牌

    Returns:
        模型详细信息
    """
    client = HuggingFaceClient(api_token)
    return client.extract_model_params(model_id)
