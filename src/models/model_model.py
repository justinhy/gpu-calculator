"""模型数据模型

定义模型的数据结构和枚举类型。
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum


class ModelFamily(str, Enum):
    """模型系列"""

    LLAMA = "llama"
    GPT = "gpt"
    QWEN = "qwen"
    CHATGLM = "chatglm"
    BERT = "bert"
    T5 = "t5"
    WHISPER = "whisper"
    STABLE_DIFFUSION = "stable_diffusion"
    OTHER = "other"


class ModelType(str, Enum):
    """模型类型"""

    LLM = "llm"  # 大语言模型
    CV = "cv"  # 计算机视觉
    AUDIO = "audio"  # 音频处理
    MULTIMODAL = "multimodal"  # 多模态
    GENERATIVE = "generative"  # 生成模型
    CLASSIFICATION = "classification"  # 分类模型
    TRANSLATION = "translation"  # 翻译模型


class DataSourceType(str, Enum):
    """数据源类型"""

    OFFICIAL_PAPER = "official_paper"
    HUGGINGFACE = "huggingface"
    MODELSCOPE = "modelscope"
    ARXIV = "arxiv"
    GITHUB = "github"
    BLOG = "blog"
    UNKNOWN = "unknown"


class DataSourceReliability(str, Enum):
    """数据源可靠性等级"""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class DataSource:
    """数据来源"""

    type: DataSourceType = field(default=DataSourceType.HUGGINGFACE)
    name: str = field(default="")
    url: str = field(default="")
    access_date: str = field(default="")
    reliability: DataSourceReliability = field(default=DataSourceReliability.MEDIUM)
    notes: Optional[str] = field(default=None)


@dataclass
class Hyperparameters:
    """超参数配置"""

    num_layers: int = field(default=0)
    hidden_size: int = field(default=0)
    num_attention_heads: int = field(default=0)
    intermediate_size: int = field(default=0)
    vocab_size: int = field(default=0)
    max_position_embeddings: int = field(default=0)
    dropout: Optional[float] = field(default=None)
    layer_norm_eps: Optional[float] = field(default=None)


@dataclass
class TrainingConfig:
    """训练配置"""

    batch_size: int = field(default=0)
    learning_rate: Optional[float] = field(default=None)
    num_epochs: int = field(default=0)
    optimizer: Optional[str] = field(default=None)
    warmup_steps: int = field(default=0)
    weight_decay: Optional[float] = field(default=None)
    gradient_clipping: Optional[float] = field(default=None)


@dataclass
class ResourceRequirements:
    """资源需求"""

    recommended_gpu_memory_gb: Optional[float] = field(default=None)
    minimum_gpu_memory_gb: Optional[float] = field(default=None)
    recommended_tflops: Optional[float] = field(default=None)
    minimum_tflops: Optional[float] = field(default=None)
    recommended_parallel_strategy: Optional[str] = field(default=None)


@dataclass
class Performance:
    """性能指标"""

    flops_per_forward: Optional[float] = field(default=None)
    flops_per_backward: Optional[float] = field(default=None)
    parameters_billion: float = field(default=0.0)
    training_flops_total: Optional[float] = field(default=None)
    inference_latency_ms: Optional[float] = field(default=None)
    throughput_tokens_per_second: Optional[float] = field(default=None)


@dataclass
class ExternalIDs:
    """外部平台ID"""

    huggingface: Optional[str] = field(default=None)
    modelscope: Optional[str] = field(default=None)
    arxiv: Optional[str] = field(default=None)
    github: Optional[str] = field(default=None)
    paper: Optional[str] = field(default=None)


@dataclass
class ModelMetadata:
    """元数据"""

    released_date: Optional[str] = field(default=None)
    publisher: Optional[str] = field(default=None)
    license: Optional[str] = field(default=None)
    tags: List[str] = field(default_factory=list)
    applications: List[str] = field(default_factory=list)
    notes: str = field(default="")
    languages: List[str] = field(default_factory=list)


@dataclass
class Model:
    """模型数据模型"""

    model_id: str = field(default="")
    name: str = field(default="")
    name_en: str = field(default="")
    alias: List[str] = field(default_factory=list)
    family: ModelFamily = field(default=ModelFamily.OTHER)
    model_type: ModelType = field(default=ModelType.LLM)
    architecture: Optional[str] = field(default=None)
    parameters_billion: float = field(default=0.0)
    hyperparameters: Optional[Hyperparameters] = field(default=None)
    performance: Optional[Performance] = field(default=None)
    training_config: Optional[TrainingConfig] = field(default=None)
    resource_requirements: Optional[ResourceRequirements] = field(default=None)
    external_ids: Optional[ExternalIDs] = field(default=None)
    data_sources: List[DataSource] = field(default_factory=list)
    metadata: ModelMetadata = field(default_factory=ModelMetadata)
    created_at: str = field(default="")
    updated_at: str = field(default="")
    version: str = field(default="1.0")

    def __post_init__(self):
        """初始化后处理"""
        # 如果metadata是None，创建空对象
        if not self.metadata:
            self.metadata = ModelMetadata()

        # 如果data_sources是None，创建空列表
        if not self.data_sources:
            self.data_sources = []

        # 如果alias是None，创建空列表
        if not self.alias:
            self.alias = []
