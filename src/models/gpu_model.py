"""GPU数据库模型 - 修复LSP错误版本"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum


class DataSourceType(str, Enum):
    """数据源类型"""

    OFFICIAL_DATASHEET = "official_datasheet"
    OFFICIAL_PAPER = "official_paper"
    OFFICIAL_REPO = "official_repo"
    OFFICIAL_DOCUMENTATION = "official_documentation"
    MODEL_HUB = "model_hub"
    VENDOR_DOCUMENTATION = "vendor_documentation"
    WIKIPEDIA = "wikipedia"
    NEWS_ARTICLE = "news_article"
    TECHNICAL_BLOG = "technical_blog"
    COMMUNITY_REPORT = "community_report"
    TECHNICAL_FORUM = "technical_forum"
    BENCHMARK_REPORT = "benchmark_report"
    USER_TEST = "user_test"
    UNKNOWN = "unknown"


class DataSourceReliability(str, Enum):
    """数据源可靠性等级"""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class DataSource:
    """数据来源"""

    name: str = field(default="")
    url: str = field(default="")
    access_date: str = field(default="")
    reliability: DataSourceReliability = field(default=DataSourceReliability.MEDIUM)
    notes: Optional[str] = field(default=None)
    author: Optional[str] = field(default=None)
    organization: Optional[str] = field(default=None)


@dataclass
class Vendor:
    """GPU厂商信息"""

    id: str = field(default="")
    name: str = field(default="")
    name_en: str = field(default="")
    country: str = field(default="")


@dataclass
class InterconnectTopology:
    """互联拓扑结构"""

    point_to_point: bool = field(default=False)
    switch: bool = field(default=False)
    mesh: bool = field(default=False)
    torus: bool = field(default=False)
    full_mesh: bool = field(default=False)
    other: Optional[str] = field(default=None)


@dataclass
class SoftwareEcosystem:
    """软件生态"""

    api: List[str] = field(default_factory=list)
    frameworks: List[str] = field(default_factory=list)
    programming_model: str = field(default="")
    compatibility: Dict[str, Any] = field(default_factory=dict)
    monitoring_tool: str = field(default="")


@dataclass
class HostInterface:
    """主机接口"""

    pcie_gen: int = field(default=0)
    pcie_lanes: int = field(default=0)
    bandwidth_gbps: float = field(default=0.0)


@dataclass
class Pricing:
    """价格信息"""

    usd_retail: Optional[float] = field(default=None)
    cny_retail: Optional[float] = field(default=None)
    cloud_hourly: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ComputePerformance:
    """计算性能"""

    fp64_tflops: Optional[float] = field(default=None)
    fp32_tflops: Optional[Dict[str, float]] = field(default_factory=dict)
    tf32_tflops: Optional[float] = field(default=None)
    fp16_tflops: Optional[float] = field(default=None)
    bf16_tflops: Optional[float] = field(default=None)
    fp8_tflops: Optional[float] = field(default=None)
    int8_tops: Optional[float] = field(default=None)
    int4_tops: Optional[float] = field(default=None)
    tpp_performance_density: Optional[float] = field(default=None)


@dataclass
class HardwareSpecs:
    """硬件规格"""

    compute_cores: Optional[Dict[str, Any]] = field(default_factory=dict)
    l1_cache_kb: Optional[int] = field(default=None)
    l2_cache_mb: Optional[int] = field(default=None)
    l3_cache_mb: Optional[int] = field(default=None)
    base_clock_mhz: Optional[int] = field(default=None)
    boost_clock_mhz: Optional[int] = field(default=None)


@dataclass
class MemorySpecs:
    """显存规格"""

    vram_gb: float = field(default=0.0)
    memory_type: str = field(default="")
    bandwidth_gbps: float = field(default=0.0)
    bus_width_bits: Optional[int] = field(default=None)
    ecc_support: bool = field(default=False)


@dataclass
class InterconnectSpecs:
    """互联规格"""

    interconnect_type: str = field(default="")
    interconnect_bandwidth_gbps: float = field(default=0.0)
    interconnect_lanes: Optional[int] = field(default=None)
    supported_topologies: List[str] = field(default_factory=list)


@dataclass
class PowerSpecs:
    """电源规格"""

    tdp_watts: int = field(default=0)
    max_power_watts: Optional[int] = field(default=None)
    power_connector: List[str] = field(default_factory=list)
    cooling: str = field(default="")


@dataclass
class FormFactorSpecs:
    """板卡规格"""

    slot_width: int = field(default=0)
    length_mm: Optional[int] = field(default=None)
    height_mm: Optional[int] = field(default=None)


@dataclass
class ArchitectureSpecs:
    """架构规格"""

    architecture_type: str = field(default="")
    architecture_generation: str = field(default="")
    process_node_nm: int = field(default=0)
    description: str = field(default="")


@dataclass
class Metadata:
    """元数据"""

    released_date: Optional[str] = field(default=None)
    applications: List[str] = field(default_factory=list)
    target_markets: List[str] = field(default_factory=list)
    notes: str = field(default="")
    tags: List[str] = field(default_factory=list)


@dataclass
class GPU:
    """GPU模型"""

    gpu_id: str = field(default="")
    name: str = field(default="")
    name_en: str = field(default="")
    alias: List[str] = field(default_factory=list)
    vendor: Vendor = field(default_factory=Vendor)
    form_factor: str = field(default="")
    architecture: ArchitectureSpecs = field(default_factory=ArchitectureSpecs)
    memory: MemorySpecs = field(default_factory=MemorySpecs)
    compute_performance: ComputePerformance = field(default_factory=ComputePerformance)
    hardware: HardwareSpecs = field(default_factory=HardwareSpecs)
    interconnect: InterconnectSpecs = field(default_factory=InterconnectSpecs)
    host_interface: HostInterface = field(default_factory=HostInterface)
    power: PowerSpecs = field(default_factory=PowerSpecs)
    physical_form_factor: FormFactorSpecs = field(default_factory=FormFactorSpecs)
    software_ecosystem: SoftwareEcosystem = field(default_factory=SoftwareEcosystem)
    pricing: Optional[Pricing] = field(default=None)
    benchmarks: Optional[Dict[str, Any]] = field(default=None)
    data_sources: List[DataSource] = field(default_factory=list)
    metadata: Metadata = field(default_factory=Metadata)
    created_at: str = field(default="")
    updated_at: str = field(default="")
    version: str = field(default="1.0")
