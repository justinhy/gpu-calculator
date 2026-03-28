"""GPU价格数据模型

定义GPU价格相关的数据结构和数据库表。
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum


class PricingSource(str, Enum):
    """价格来源"""

    AWS = "aws"
    GCP = "gcp"
    AZURE = "azure"
    LOCAL_RETAIL = "local_retail"
    THIRD_PARTY = "third_party"


class PricingRegion(str, Enum):
    """价格区域"""

    US_EAST = "us_east"
    US_WEST = "us_west"
    EU_WEST = "eu_west"
    ASIA_EAST = "asia_east"
    CHINA = "china"


@dataclass
class GPUPricing:
    """GPU价格数据类"""

    gpu_id: str  # 关联的GPU ID
    source: PricingSource  # 价格来源
    region: PricingRegion  # 价格区域

    # 价格信息
    hourly_price_usd: Optional[float] = None  # 按小时价格（美元）
    monthly_price_usd: Optional[float] = None  # 按月价格（美元）
    upfront_cost_usd: Optional[float] = None  # 预付费（美元）

    # 额外费用
    data_transfer_cost_gb_usd: float = 0.09  # 数据传输费用（每GB美元）
    storage_cost_gb_month_usd: float = 0.02  # 存储费用（每GB每月美元）

    # 优惠信息
    spot_discount: float = 0.0  # Spot实例折扣（0-1）
    reserved_discount: float = 0.0  # 保留实例折扣（0-1）

    # 元数据
    currency: str = "USD"
    last_updated: datetime = field(default_factory=datetime.utcnow)
    is_active: bool = True
    notes: str = ""

    # 来源URL
    source_url: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "gpu_id": self.gpu_id,
            "source": self.source.value,
            "region": self.region.value,
            "hourly_price_usd": self.hourly_price_usd,
            "monthly_price_usd": self.monthly_price_usd,
            "upfront_cost_usd": self.upfront_cost_usd,
            "data_transfer_cost_gb_usd": self.data_transfer_cost_gb_usd,
            "storage_cost_gb_month_usd": self.storage_cost_gb_month_usd,
            "spot_discount": self.spot_discount,
            "reserved_discount": self.reserved_discount,
            "currency": self.currency,
            "last_updated": self.last_updated.isoformat(),
            "is_active": self.is_active,
            "notes": self.notes,
            "source_url": self.source_url,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GPUPricing":
        """从字典创建"""
        return cls(
            gpu_id=data["gpu_id"],
            source=PricingSource(data["source"]),
            region=PricingRegion(data["region"]),
            hourly_price_usd=data.get("hourly_price_usd"),
            monthly_price_usd=data.get("monthly_price_usd"),
            upfront_cost_usd=data.get("upfront_cost_usd"),
            data_transfer_cost_gb_usd=data.get("data_transfer_cost_gb_usd", 0.09),
            storage_cost_gb_month_usd=data.get("storage_cost_gb_month_usd", 0.02),
            spot_discount=data.get("spot_discount", 0.0),
            reserved_discount=data.get("reserved_discount", 0.0),
            currency=data.get("currency", "USD"),
            last_updated=datetime.fromisoformat(data["last_updated"])
            if "last_updated" in data
            else datetime.utcnow(),
            is_active=data.get("is_active", True),
            notes=data.get("notes", ""),
            source_url=data.get("source_url"),
        )


@dataclass
class PricingHistory:
    """价格历史数据类"""

    pricing_id: int  # 价格记录ID
    gpu_id: str  # GPU ID
    source: PricingSource  # 价格来源
    region: PricingRegion  # 价格区域

    # 历史价格
    old_price_usd: float  # 旧价格
    new_price_usd: float  # 新价格
    price_change: float  # 价格变化
    price_change_pct: float  # 价格变化百分比

    # 时间戳
    timestamp: datetime = field(default_factory=datetime.utcnow)
    effective_date: Optional[datetime] = None  # 生效日期

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "pricing_id": self.pricing_id,
            "gpu_id": self.gpu_id,
            "source": self.source.value,
            "region": self.region.value,
            "old_price_usd": self.old_price_usd,
            "new_price_usd": self.new_price_usd,
            "price_change": self.price_change,
            "price_change_pct": self.price_change_pct,
            "timestamp": self.timestamp.isoformat(),
            "effective_date": self.effective_date.isoformat()
            if self.effective_date
            else None,
        }


# AWS GPU定价示例数据
AWS_GPU_PRICING = {
    "nvidia_a100_80g": {
        "source": PricingSource.AWS,
        "us_east": {"hourly": 3.06, "monthly": 2219},
        "us_west": {"hourly": 3.06, "monthly": 2219},
        "eu_west": {"hourly": 3.47, "monthly": 2504},
        "asia_east": {"hourly": 3.47, "monthly": 2504},
        "china": {"hourly": 5.50, "monthly": 3972},
    },
    "nvidia_h100_80g": {
        "source": PricingSource.AWS,
        "us_east": {"hourly": 7.00, "monthly": 5067},
        "us_west": {"hourly": 7.00, "monthly": 5067},
        "eu_west": {"hourly": 7.95, "monthly": 5754},
        "asia_east": {"hourly": 7.95, "monthly": 5754},
        "china": {"hourly": 12.50, "monthly": 9100},
    },
    "nvidia_h200_141g": {
        "source": PricingSource.AWS,
        "us_east": {"hourly": 8.50, "monthly": 6152},
        "us_west": {"hourly": 8.50, "monthly": 6152},
        "eu_west": {"hourly": 9.65, "monthly": 6983},
        "asia_east": {"hourly": 9.65, "monthly": 6983},
        "china": {"hourly": 15.20, "monthly": 11000},
    },
    "nvidia_rtx4090_24g": {
        "source": PricingSource.THIRD_PARTY,
        "us_east": {"hourly": 0.80, "monthly": 580},
        "us_west": {"hourly": 0.80, "monthly": 580},
        "eu_west": {"hourly": 0.90, "monthly": 650},
        "asia_east": {"hourly": 0.90, "monthly": 650},
        "china": {"hourly": 1.20, "monthly": 870},
    },
    "nvidia_rtx5090_32g": {
        "source": PricingSource.THIRD_PARTY,
        "us_east": {"hourly": 1.50, "monthly": 1088},
        "us_west": {"hourly": 1.50, "monthly": 1088},
        "eu_west": {"hourly": 1.70, "monthly": 1230},
        "asia_east": {"hourly": 1.70, "monthly": 1230},
        "china": {"hourly": 2.20, "monthly": 1594},
    },
    "huawei_ascend_910b3": {
        "source": PricingSource.THIRD_PARTY,
        "us_east": {"hourly": 2.50, "monthly": 1813},
        "us_west": {"hourly": 2.50, "monthly": 1813},
        "eu_west": {"hourly": 2.80, "monthly": 2028},
        "asia_east": {"hourly": 2.80, "monthly": 2028},
        "china": {"hourly": 1.80, "monthly": 1304},
    },
    "maxia_c500": {
        "source": PricingSource.THIRD_PARTY,
        "us_east": {"hourly": 2.20, "monthly": 1595},
        "us_west": {"hourly": 2.20, "monthly": 1595},
        "eu_west": {"hourly": 2.50, "monthly": 1813},
        "asia_east": {"hourly": 2.50, "monthly": 1813},
        "china": {"hourly": 1.60, "monthly": 1160},
    },
    "iluvatar_tianga150": {
        "source": PricingSource.THIRD_PARTY,
        "us_east": {"hourly": 1.80, "monthly": 1304},
        "us_west": {"hourly": 1.80, "monthly": 1304},
        "eu_west": {"hourly": 2.00, "monthly": 1450},
        "asia_east": {"hourly": 2.00, "monthly": 1450},
        "china": {"hourly": 1.30, "monthly": 942},
    },
    "iluvatar_zhikai100": {
        "source": PricingSource.THIRD_PARTY,
        "us_east": {"hourly": 0.60, "monthly": 435},
        "us_west": {"hourly": 0.60, "monthly": 435},
        "eu_west": {"hourly": 0.70, "monthly": 507},
        "asia_east": {"hourly": 0.70, "monthly": 507},
        "china": {"hourly": 0.45, "monthly": 326},
    },
}


def get_gpu_pricing(
    gpu_id: str,
    region: PricingRegion = PricingRegion.US_EAST,
    source: Optional[PricingSource] = None,
) -> Optional[GPUPricing]:
    """
    获取GPU价格

    Args:
        gpu_id: GPU ID
        region: 价格区域
        source: 价格来源（如果为None，使用最佳价格）

    Returns:
        GPU价格对象，如果GPU不存在则返回None
    """
    if gpu_id not in AWS_GPU_PRICING:
        return None

    gpu_pricing_data = AWS_GPU_PRICING[gpu_id]

    # 如果指定了来源，使用该来源的价格
    if source and source != gpu_pricing_data["source"]:
        # 这里可以实现多个来源的价格比较
        pass

    # 获取指定区域的价格
    region_prices = gpu_pricing_data.get(region.value)
    if not region_prices:
        # 如果该区域没有价格，使用美国东部价格
        region_prices = gpu_pricing_data.get("us_east")

    if not region_prices:
        return None

    # 计算月度价格（730小时/月）
    monthly_price = region_prices.get("monthly")
    hourly_price = region_prices.get("hourly")
    if not monthly_price and hourly_price:
        monthly_price = hourly_price * 730
    elif monthly_price and not hourly_price:
        hourly_price = monthly_price / 730

    return GPUPricing(
        gpu_id=gpu_id,
        source=gpu_pricing_data["source"],
        region=region,
        hourly_price_usd=hourly_price,
        monthly_price_usd=monthly_price,
    )


def get_all_pricings(
    region: PricingRegion = PricingRegion.US_EAST,
) -> Dict[str, GPUPricing]:
    """
    获取所有GPU的价格

    Args:
        region: 价格区域

    Returns:
        GPU ID到价格对象的映射
    """
    pricings = {}
    for gpu_id in AWS_GPU_PRICING.keys():
        pricing = get_gpu_pricing(gpu_id, region)
        if pricing:
            pricings[gpu_id] = pricing
    return pricings


def calculate_training_cost(
    gpu_id: str,
    num_gpus: int,
    training_hours: float,
    region: PricingRegion = PricingRegion.US_EAST,
    use_spot: bool = False,
) -> Dict[str, float]:
    """
    计算训练成本

    Args:
        gpu_id: GPU ID
        num_gpus: GPU数量
        training_hours: 训练时长（小时）
        region: 价格区域
        use_spot: 是否使用Spot实例

    Returns:
        成本字典，包括小时成本、总成本、节省金额
    """
    pricing = get_gpu_pricing(gpu_id, region)
    if not pricing:
        return {}

    hourly_cost = pricing.hourly_price_usd * num_gpus
    if use_spot:
        hourly_cost *= 1 - pricing.spot_discount

    total_cost = hourly_cost * training_hours

    savings = 0.0
    if use_spot:
        original_cost = pricing.hourly_price_usd * num_gpus * training_hours
        savings = original_cost - total_cost

    return {
        "hourly_cost_usd": hourly_cost,
        "total_cost_usd": total_cost,
        "savings_usd": savings,
        "savings_pct": (savings / (total_cost + savings)) * 100 if savings > 0 else 0.0,
    }
