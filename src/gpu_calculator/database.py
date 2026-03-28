"""GPU数据库初始化和数据管理"""

import json
import sys
import os
from typing import List, Dict, Optional
from pathlib import Path

# 添加src目录到Python路径
current_dir = Path(__file__).resolve().parent
src_dir = current_dir.parent
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float,
    Boolean,
    JSON,
    DateTime,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from core.config import db_config
from .db_models import GPUModel, Base

# 使用配置模块创建数据库引擎
engine = create_engine(
    db_config.get_database_url(),
    echo=db_config.echo,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class GPUManager:
    """GPU数据库管理器"""

    def __init__(self, db_session=None):
        self.session = db_session or SessionLocal()

    def get_all_gpus(self) -> List[GPUModel]:
        """获取所有GPU"""
        return self.session.query(GPUModel).all()

    def get_gpu_by_id(self, gpu_id: str) -> Optional[GPUModel]:
        """根据ID获取GPU"""
        return self.session.query(GPUModel).filter(GPUModel.gpu_id == gpu_id).first()

    def search_gpus(self, **filters) -> List[GPUModel]:
        """搜索GPU"""
        query = self.session.query(GPUModel)

        if "vendor_id" in filters:
            query = query.filter(GPUModel.vendor["id"].astext == filters["vendor_id"])
        if "min_memory_gb" in filters:
            query = query.filter(
                GPUModel.memory["vram_gb"].cast(Float) >= filters["min_memory_gb"]
            )
        if "max_memory_gb" in filters:
            query = query.filter(
                GPUModel.memory["vram_gb"].cast(Float) <= filters["max_memory_gb"]
            )
        if "min_fp16_tflops" in filters:
            query = query.filter(
                GPUModel.compute_performance["fp16_tflops"].cast(Float)
                >= filters["min_fp16_tflops"]
            )

        return query.all()

    def compare_gpus(self, gpu_ids: List[str]) -> Dict[str, GPUModel]:
        """对比多个GPU"""
        return {gpu_id: self.get_gpu_by_id(gpu_id) for gpu_id in gpu_ids}

    def create_gpu(self, gpu_data: dict) -> GPUModel:
        """创建新GPU"""
        gpu = GPUModel(**gpu_data)
        self.session.add(gpu)
        self.session.commit()
        return gpu

    def update_gpu(self, gpu_id: str, update_data: dict) -> Optional[GPUModel]:
        """更新GPU信息"""
        gpu = self.get_gpu_by_id(gpu_id)
        if gpu:
            for key, value in update_data.items():
                if hasattr(gpu, key):
                    setattr(gpu, key, value)
            self.session.commit()
        return gpu

    def delete_gpu(self, gpu_id: str) -> bool:
        """删除GPU"""
        gpu = self.get_gpu_by_id(gpu_id)
        if gpu:
            self.session.delete(gpu)
            self.session.commit()
            return True
        return False

    def get_vendors(self) -> List[Dict]:
        """获取所有厂商"""
        gpus = self.get_all_gpus()
        vendors = {}
        for gpu in gpus:
            vendor_id = gpu.vendor.get("id", "") if isinstance(gpu.vendor, dict) else ""
            if vendor_id not in vendors:
                vendors[vendor_id] = {
                    "id": vendor_id,
                    "name": gpu.vendor.get("name", "")
                    if isinstance(gpu.vendor, dict)
                    else "",
                    "name_en": gpu.vendor.get("name_en", "")
                    if isinstance(gpu.vendor, dict)
                    else "",
                    "country": gpu.vendor.get("country", "")
                    if isinstance(gpu.vendor, dict)
                    else "",
                }
        return list(vendors.values())

    def close(self):
        """关闭数据库会话"""
        self.session.close()


# Phase 1: 初始化GPU数据（9款）
INITIAL_GPUS = {
    "nvidia_a100_80g": {
        "gpu_id": "nvidia_a100_80g",
        "name": "NVIDIA A100 80GB",
        "name_en": "NVIDIA A100 80GB",
        "alias": ["A100 80G", "A100-80G"],
        "vendor": {
            "id": "nvidia",
            "name": "NVIDIA",
            "name_en": "NVIDIA",
            "country": "USA",
        },
        "form_factor": "PCIe/SXM",
        "architecture": {
            "type": "Ampere",
            "generation": "Ampere",
            "process_node_nm": 7,
            "description": "NVIDIA Ampere架构",
        },
        "memory": {
            "vram_gb": 80.0,
            "memory_type": "HBM2e",
            "bandwidth_gbps": 2039.0,
            "bus_width_bits": 5120,
            "ecc_support": True,
        },
        "compute_performance": {
            "fp64_tflops": 19.5,
            "fp32_tflops": 19.5,
            "tf32_tflops": 312.0,
            "fp16_tflops": 624.0,
            "bf16_tflops": 624.0,
            "int8_tops": 1248.0,
        },
        "hardware": {
            "compute_cores": {"cuda_cores": 6912, "tensor_cores": 432},
            "l2_cache_mb": 40,
            "base_clock_mhz": 1410,
            "boost_clock_mhz": 1593,
        },
        "interconnect": {
            "interconnect_type": "NVLink",
            "interconnect_bandwidth_gbps": 600.0,
            "interconnect_lanes": 12,
            "supported_topologies": ["point_to_point", "switch"],
        },
        "host_interface": {"pcie": {"gen": 4, "lanes": 16, "bandwidth_gbps": 64.0}},
        "power": {"tdp_watts": 400},
        "software_ecosystem": {
            "api": ["CUDA"],
            "frameworks": ["PyTorch", "TensorFlow"],
            "programming_model": "CUDA",
            "compatibility": {"cuda_compatible": True, "cuda_version": "11.x"},
            "monitoring_tool": "nvidia-smi",
        },
        "pricing": {
            "cloud_hourly": {
                "aws": {"average": 3.91},
                "gcp": {"average": 3.67},
                "azure": {"average": 3.82},
            }
        },
        "status": "production",
        "metadata": {
            "released_date": "2020-Q2",
            "applications": ["训练", "推理"],
            "target_markets": ["数据中心"],
            "notes": "NVIDIA Ampere架构，A100是主流训练GPU",
        },
        "data_sources": [
            {
                "type": "official_datasheet",
                "name": "NVIDIA A100官方数据表",
                "url": "https://www.nvidia.com/content/dam/en-zz/Solutions/Data-Center/a100/pdf/nvidia-a100-datasheet-us-nvidia-1758950-r4-web.pdf",
                "access_date": "2025-01-18",
                "reliability": "high",
                "notes": "官方发布规格，权威可信",
            }
        ],
        "version": "1.0",
    },
    "nvidia_h100_80g": {
        "gpu_id": "nvidia_h100_80g",
        "name": "NVIDIA H100 80GB",
        "name_en": "NVIDIA H100 80GB",
        "alias": ["H100 80G", "H100-80G"],
        "vendor": {
            "id": "nvidia",
            "name": "NVIDIA",
            "name_en": "NVIDIA",
            "country": "USA",
        },
        "form_factor": "PCIe/SXM",
        "architecture": {
            "type": "Hopper",
            "generation": "Hopper",
            "process_node_nm": 4,
            "description": "NVIDIA Hopper架构",
        },
        "memory": {
            "vram_gb": 80.0,
            "memory_type": "HBM3",
            "bandwidth_gbps": 3350.0,
            "bus_width_bits": 5120,
            "ecc_support": True,
        },
        "compute_performance": {
            "fp64_tflops": 34.0,
            "fp32_tflops": 67.0,
            "fp16_tflops": 1980.0,
            "bf16_tflops": 1980.0,
            "int8_tops": 3960.0,
        },
        "hardware": {
            "compute_cores": {"cuda_cores": 13280, "tensor_cores": 680},
            "l2_cache_mb": 50,
            "base_clock_mhz": 1830,
            "boost_clock_mhz": 2670,
        },
        "interconnect": {
            "interconnect_type": "NVLink",
            "interconnect_bandwidth_gbps": 900.0,
            "interconnect_lanes": 18,
            "supported_topologies": ["point_to_point", "switch"],
        },
        "host_interface": {"pcie": {"gen": 5, "lanes": 16, "bandwidth_gbps": 128.0}},
        "power": {"tdp_watts": 700},
        "software_ecosystem": {
            "api": ["CUDA"],
            "frameworks": ["PyTorch", "TensorFlow"],
            "programming_model": "CUDA",
            "compatibility": {"cuda_compatible": True, "cuda_version": "12.x"},
            "monitoring_tool": "nvidia-smi",
        },
        "pricing": {
            "cloud_hourly": {
                "aws": {"average": 3.90},
                "gcp": {"average": 3.00},
                "azure": {"average": 3.91},
            }
        },
        "status": "production",
        "metadata": {
            "released_date": "2022-Q3",
            "applications": ["训练", "推理"],
            "target_markets": ["数据中心"],
            "notes": "NVIDIA Hopper架构，H100是最新训练GPU",
        },
        "data_sources": [
            {
                "type": "official_datasheet",
                "name": "NVIDIA H100官方数据表",
                "url": "https://www.nvidia.com/content/dam/en-zz/Solutions/Data-Center/h100/pdf/nvidia-h100-datasheet-us-nvidia-91742.pdf",
                "access_date": "2025-01-18",
                "reliability": "high",
                "notes": "官方发布规格，权威可信",
            }
        ],
        "version": "1.0",
    },
    "nvidia_h200_141g": {
        "gpu_id": "nvidia_h200_141g",
        "name": "NVIDIA H200 141GB",
        "name_en": "NVIDIA H200 141GB",
        "alias": ["H200 141G", "H200-141G"],
        "vendor": {
            "id": "nvidia",
            "name": "NVIDIA",
            "name_en": "NVIDIA",
            "country": "USA",
        },
        "form_factor": "PCIe/SXM",
        "architecture": {
            "type": "Hopper",
            "generation": "Hopper",
            "process_node_nm": 4,
            "description": "NVIDIA Hopper架构（增强版）",
        },
        "memory": {
            "vram_gb": 141.0,
            "memory_type": "HBM3e",
            "bandwidth_gbps": 4800.0,
            "bus_width_bits": 5120,
            "ecc_support": True,
        },
        "compute_performance": {"fp16_tflops": 1980.0, "bf16_tflops": 1980.0},
        "hardware": {
            "l2_cache_mb": 50,
        },
        "interconnect": {
            "interconnect_type": "NVLink",
            "interconnect_bandwidth_gbps": 900.0,
            "interconnect_lanes": 18,
        },
        "host_interface": {"pcie": {"gen": 5, "lanes": 16, "bandwidth_gbps": 128.0}},
        "software_ecosystem": {
            "api": ["CUDA"],
            "frameworks": ["PyTorch"],
            "monitoring_tool": "nvidia-smi",
        },
        "pricing": {"cloud_hourly": {"aws": {"average": 3.91}}},
        "status": "production",
        "metadata": {
            "released_date": "2024-Q4",
            "applications": ["训练", "推理"],
            "target_markets": ["数据中心"],
            "notes": "NVIDIA H200，HBM3e 141GB显存",
        },
        "data_sources": [
            {
                "type": "official_datasheet",
                "name": "NVIDIA H200官方数据表",
                "url": "https://www.nvidia.com/en-us/data-center/h200/",
                "access_date": "2025-01-18",
                "reliability": "high",
                "notes": "官方发布规格",
            }
        ],
        "version": "1.0",
    },
    "nvidia_rtx4090_24g": {
        "gpu_id": "nvidia_rtx4090_24g",
        "name": "NVIDIA RTX 4090 24GB",
        "name_en": "NVIDIA RTX 4090 24GB",
        "alias": ["RTX 4090", "4090"],
        "vendor": {
            "id": "nvidia",
            "name": "NVIDIA",
            "name_en": "NVIDIA",
            "country": "USA",
        },
        "form_factor": "PCIe",
        "architecture": {
            "type": "Ada Lovelace",
            "generation": "Ada",
            "process_node_nm": 4,
            "description": "NVIDIA Ada Lovelace架构",
        },
        "memory": {
            "vram_gb": 24.0,
            "memory_type": "GDDR6X",
            "bandwidth_gbps": 1008.0,
            "bus_width_bits": 384,
            "ecc_support": False,
        },
        "compute_performance": {
            "fp32_tflops": 82.6,
            "fp16_tflops": 330.2,
            "int8_tops": 660.4,
        },
        "hardware": {
            "compute_cores": {"cuda_cores": 16384, "tensor_cores": 512},
            "l2_cache_mb": 24,
            "base_clock_mhz": 2235,
            "boost_clock_mhz": 2520,
        },
        "interconnect": {
            "interconnect_type": "PCIe",
            "interconnect_bandwidth_gbps": 64.0,
            "interconnect_lanes": 16,
        },
        "host_interface": {"pcie": {"gen": 4, "lanes": 16, "bandwidth_gbps": 64.0}},
        "power": {"tdp_watts": 450},
        "software_ecosystem": {
            "api": ["CUDA"],
            "frameworks": ["PyTorch", "TensorFlow"],
            "monitoring_tool": "nvidia-smi",
        },
        "status": "production",
        "metadata": {
            "released_date": "2022-Q3",
            "applications": ["推理", "小规模训练"],
            "target_markets": ["游戏", "专业视觉"],
        },
        "data_sources": [
            {
                "type": "official_datasheet",
                "name": "NVIDIA RTX 4090官方数据表",
                "url": "https://www.nvidia.com/en-us/geforce/graphics-cards/rtx-4090/",
                "access_date": "2025-01-18",
                "reliability": "high",
                "notes": "官方发布规格",
            }
        ],
        "version": "1.0",
    },
    "nvidia_rtx5090_32g": {
        "gpu_id": "nvidia_rtx5090_32g",
        "name": "NVIDIA RTX 5090 32GB",
        "name_en": "NVIDIA RTX 5090 32GB",
        "alias": ["RTX 5090", "5090"],
        "vendor": {
            "id": "nvidia",
            "name": "NVIDIA",
            "name_en": "NVIDIA",
            "country": "USA",
        },
        "form_factor": "PCIe",
        "architecture": {
            "type": "Blackwell",
            "generation": "Blackwell",
            "process_node_nm": 4,
            "description": "NVIDIA Blackwell架构",
        },
        "memory": {
            "vram_gb": 32.0,
            "memory_type": "GDDR7",
            "bandwidth_gbps": 1792.0,
            "bus_width_bits": 512,
            "ecc_support": False,
        },
        "compute_performance": {
            "fp32_tflops": 104.8,
            "fp16_tflops": 165.0,
            "int8_tops": 3352.0,
        },
        "hardware": {
            "compute_cores": {"cuda_cores": 21760, "tensor_cores": 680},
            "l2_cache_mb": 96,
            "base_clock_mhz": 2010,
            "boost_clock_mhz": 2410,
        },
        "interconnect": {
            "interconnect_type": "PCIe",
            "interconnect_bandwidth_gbps": 128.0,
            "interconnect_lanes": 16,
        },
        "host_interface": {"pcie": {"gen": 5, "lanes": 16, "bandwidth_gbps": 128.0}},
        "power": {"tdp_watts": 575},
        "software_ecosystem": {
            "api": ["CUDA"],
            "frameworks": ["PyTorch"],
            "monitoring_tool": "nvidia-smi",
        },
        "status": "production",
        "metadata": {
            "released_date": "2025-01-30",
            "applications": ["推理", "中规模训练"],
            "notes": "Blackwell架构，GDDR7显存",
        },
        "data_sources": [
            {
                "type": "official_datasheet",
                "name": "NVIDIA RTX 5090官方数据表",
                "url": "https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/",
                "access_date": "2025-01-18",
                "reliability": "high",
                "notes": "官方发布规格",
            }
        ],
        "version": "1.0",
    },
    "huawei_ascend_910b3": {
        "gpu_id": "huawei_ascend_910b3",
        "name": "华为昇腾910B3",
        "name_en": "Huawei Ascend 910B3",
        "alias": ["昇腾910B3", "Ascend 910B3", "910B3"],
        "vendor": {
            "id": "huawei",
            "name": "华为",
            "name_en": "Huawei",
            "country": "China",
        },
        "form_factor": "PCIe",
        "architecture": {
            "type": "Da Vinci",
            "generation": "Da Vinci Max",
            "process_node_nm": 7,
            "description": "华为自研达芬奇3D Cube架构",
        },
        "memory": {
            "vram_gb": 64.0,
            "memory_type": "HBM3e",
            "bandwidth_gbps": 1200.0,
            "bus_width_bits": 4096,
            "ecc_support": True,
        },
        "compute_performance": {
            "fp16_tflops": 313.0,
            "bf16_tflops": 313.0,
            "int8_tops": 640.0,
        },
        "hardware": {
            "compute_cores": {"davinci_cores": 32},
            "l2_cache_mb": 64,
        },
        "interconnect": {
            "interconnect_type": "HCCS",
            "interconnect_bandwidth_gbps": 400.0,
            "interconnect_lanes": 4,
        },
        "host_interface": {"pcie": {"gen": 4, "lanes": 16, "bandwidth_gbps": 64.0}},
        "power": {"tdp_watts": 350},
        "software_ecosystem": {
            "api": ["CANN"],
            "frameworks": ["MindSpore", "PyTorch"],
            "programming_model": "MindStudio",
            "compatibility": {
                "cuda_compatible": False,
                "notes": "使用华为CANN生态，需适配代码",
            },
            "monitoring_tool": "npu-smi",
        },
        "status": "production",
        "metadata": {
            "released_date": "2024-Q3",
            "applications": ["训练", "推理"],
            "target_markets": ["政企", "科研"],
            "notes": "采用中芯国际N+1工艺（等效7nm）",
        },
        "data_sources": [
            {
                "type": "official_datasheet",
                "name": "华为昇腾910B3产品规格",
                "url": "https://www.hiascend.com/product/ascend-910b3",
                "access_date": "2025-01-18",
                "reliability": "high",
                "notes": "官方发布规格",
            },
            {
                "type": "news_article",
                "name": "一文看懂华为昇腾芯片",
                "url": "https://news.qq.com/rain/a/20250604A07ITG00",
                "access_date": "2025-01-18",
                "reliability": "medium",
                "notes": "媒体报道，需要交叉验证",
            },
            {
                "type": "community_report",
                "name": "华为昇腾910B GPU卡子型号说明",
                "url": "https://www.cndba.cn/dave/article/131753",
                "access_date": "2025-01-18",
                "reliability": "medium",
                "notes": "社区总结，部分数据为市场俗称",
            },
        ],
        "version": "1.0",
    },
    "maxia_c500": {
        "gpu_id": "maxia_c500",
        "name": "沐曦曦云C500",
        "name_en": "Maxia XiYun C500",
        "alias": ["沐曦C500", "曦云C500", "C500"],
        "vendor": {
            "id": "maxia",
            "name": "沐曦股份",
            "name_en": "Maxia/MetaX",
            "country": "China",
        },
        "form_factor": "PCIe",
        "architecture": {
            "type": "XCORE",
            "generation": "XCORE 1.0",
            "process_node_nm": 7,
            "description": "沐曦自研通用GPU架构",
        },
        "memory": {
            "vram_gb": 64.0,
            "memory_type": "HBM2e",
            "bandwidth_gbps": 1800.0,
            "bus_width_bits": 4096,
            "ecc_support": True,
        },
        "compute_performance": {
            "fp32_tflops": {"vector": 18.0, "matrix": 36.0, "standard": 15.0},
            "tf32_tflops": 140.0,
            "fp16_tflops": 280.0,
            "bf16_tflops": 280.0,
            "int8_tops": 560.0,
        },
        "hardware": {"compute_cores": {"description": "基于XCORE架构的通用计算核心"}},
        "interconnect": {
            "interconnect_type": "MetaXLink",
            "interconnect_bandwidth_gbps": 700.0,
            "interconnect_lanes": 7,
            "supported_topologies": ["switch", "full_mesh"],
        },
        "host_interface": {"pcie": {"gen": 4, "lanes": 16, "bandwidth_gbps": 64.0}},
        "power": {"tdp_watts": 350},
        "software_ecosystem": {
            "api": ["MXMACA"],
            "frameworks": ["PyTorch", "TensorFlow"],
            "programming_model": "MXMACA Stack",
            "compatibility": {
                "cuda_compatible": True,
                "cuda_version": "兼容层",
                "notes": "API层面兼容CUDA生态",
            },
            "monitoring_tool": "mx-smi",
        },
        "status": "production",
        "metadata": {
            "released_date": "2023-06",
            "applications": ["大模型训练", "推理", "通用计算"],
            "target_markets": ["数据中心"],
            "notes": "整体性能接近NVIDIA A100水平，支持千亿参数级模型训练",
        },
        "data_sources": [
            {
                "type": "official_datasheet",
                "name": "沐曦曦云C500产品规格",
                "url": "https://www.metax-tech.com/prod.html?cid=107&id=21",
                "access_date": "2025-01-18",
                "reliability": "high",
                "notes": "官方发布规格",
            },
            {
                "type": "vendor_documentation",
                "name": "曦云C500技术文档",
                "url": "https://ai.gitee.com/docs/compute/clusters_gpu/mx_gpu",
                "access_date": "2025-01-18",
                "reliability": "high",
                "notes": "官方技术文档",
            },
            {
                "type": "wikipedia",
                "name": "MetaX - Wikipedia",
                "url": "https://en.wikipedia.org/wiki/MetaX",
                "access_date": "2025-01-18",
                "reliability": "medium",
                "notes": "维基百科条目",
            },
        ],
        "version": "1.0",
    },
    "iluvatar_tianga150": {
        "gpu_id": "iluvatar_tianga150",
        "name": "天数智芯天垓150",
        "name_en": "Iluvatar CoreX TianGai 150",
        "alias": ["天垓150", "TianGai 150", "BI-V150"],
        "vendor": {
            "id": "iluvatar",
            "name": "天数智芯",
            "name_en": "Iluvatar CoreX",
            "country": "China",
        },
        "form_factor": "PCIe",
        "architecture": {
            "type": "General GPU",
            "process_node_nm": 7,
            "description": "天数智芯自研通用GPU架构",
        },
        "memory": {
            "vram_gb": 64.0,
            "memory_type": "GDDR6",
            "bandwidth_gbps": 800.0,
            "bus_width_bits": 4096,
            "ecc_support": True,
        },
        "compute_performance": {
            "fp32_tflops": {"with_tcu": 37.0, "without_tcu": 15.0, "standard": 15.0},
            "fp16_tflops": {"with_tcu": 147.0, "without_tcu": 37.0, "standard": 147.0},
            "int8_tops": 295.0,
            "tpp_performance_density": 3040.0,
        },
        "hardware": {
            "compute_cores": {"description": "通用GPU架构，支持标量、矢量、张量运算"},
            "frequency_mhz": 1500,
        },
        "interconnect": {
            "interconnect_type": "PCIe",
            "interconnect_bandwidth_gbps": 64.0,
            "interconnect_lanes": 16,
        },
        "host_interface": {"pcie": {"gen": 4, "lanes": 16, "bandwidth_gbps": 64.0}},
        "power": {"tdp_watts": 250},
        "software_ecosystem": {
            "api": ["Iluvatar API"],
            "frameworks": ["PyTorch", "TensorFlow"],
            "monitoring_tool": "iluvatar-smi",
        },
        "status": "production",
        "metadata": {
            "released_date": "2023-2024",
            "applications": ["训练", "推理", "通用计算"],
            "target_markets": ["数据中心"],
            "notes": "支持200余种AI模型，兼容CUDA大致方向",
        },
        "data_sources": [
            {
                "type": "official_datasheet",
                "name": "天数智芯天垓150产品说明书",
                "url": "https://www.iluvatar.com/productDetails?fullCode=cpjs-yj-xlxl-tg150",
                "access_date": "2025-01-18",
                "reliability": "high",
                "notes": "官方发布规格",
            },
            {
                "type": "technical_forum",
                "name": "天数智芯天垓150技术问题讨论",
                "url": "https://ask.csdn.net/questions/8745016",
                "access_date": "2025-01-18",
                "reliability": "medium",
                "notes": "CSDN技术论坛讨论",
            },
        ],
        "version": "1.0",
    },
    "iluvatar_zhikai100": {
        "gpu_id": "iluvatar_zhikai100",
        "name": "天数智芯智铠100",
        "name_en": "Iluvatar CoreX ZhiKai 100",
        "alias": ["智铠100", "ZhiKai 100"],
        "vendor": {
            "id": "iluvatar",
            "name": "天数智芯",
            "name_en": "Iluvatar CoreX",
            "country": "China",
        },
        "form_factor": "PCIe",
        "architecture": {
            "type": "General GPU",
            "generation": "Gen2",
            "process_node_nm": 7,
            "description": "天数智芯第二代通用GPU架构（推理专用）",
        },
        "memory": {
            "vram_gb": 32.0,
            "memory_type": "GDDR6",
            "bandwidth_gbps": 800.0,
            "bus_width_bits": 4096,
            "ecc_support": True,
        },
        "compute_performance": {
            "fp32_tflops": 24.0,
            "fp16_tflops": 96.0,
            "int8_tops": 384.0,
        },
        "hardware": {
            "compute_cores": {"description": "通用GPU架构，支持标量、矢量、张量运算"}
        },
        "interconnect": {
            "interconnect_type": "PCIe",
            "interconnect_bandwidth_gbps": 64.0,
            "interconnect_lanes": 16,
        },
        "host_interface": {"pcie": {"gen": 4, "lanes": 16, "bandwidth_gbps": 64.0}},
        "power": {"tdp_watts": 150},
        "software_ecosystem": {
            "api": ["Iluvatar API"],
            "frameworks": ["PyTorch", "TensorFlow"],
            "monitoring_tool": "iluvatar-smi",
        },
        "status": "production",
        "metadata": {
            "released_date": "2022-12",
            "applications": ["AI推理", "视频处理", "智慧城市"],
            "notes": "专注推理，性价比高",
        },
        "data_sources": [
            {
                "type": "news_article",
                "name": "天数智芯发布通用GPU推理产品智铠100",
                "url": "https://www.sohu.com/a/619425356_114760",
                "access_date": "2025-01-18",
                "reliability": "medium",
                "notes": "媒体报道",
            }
        ],
        "version": "1.0",
    },
}


def initialize_database():
    """初始化数据库和GPU数据"""

    # 创建数据库表
    Base.metadata.create_all(bind=engine)

    # 创建GPU管理器
    gpu_manager = GPUManager()
    session = gpu_manager.session

    # 初始化GPU数据
    existing_count = session.query(GPUModel).count()
    print(f"现有GPU数量: {existing_count}")

    if existing_count == 0:
        print("开始初始化GPU数据...")
        for gpu_id, gpu_data in INITIAL_GPUS.items():
            try:
                gpu = gpu_manager.create_gpu(gpu_data)
                print(f"  [OK] 创建GPU: {gpu_data['name']}")
            except Exception as e:
                print(f"  [FAIL] 创建GPU失败 {gpu_data['name']}: {e}")
    else:
        print(f"数据库已包含{existing_count}款GPU数据，跳过初始化")

    session.close()
    print("\n数据库初始化完成！")

    return gpu_manager


if __name__ == "__main__":
    initialize_database()
