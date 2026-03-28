"""GPU数据库ORM模型"""

from sqlalchemy import Column, Integer, String, Float, Boolean, JSON, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class GPUModel(Base):
    """GPU数据库模型"""

    __tablename__ = "gpus"

    id = Column(Integer, primary_key=True, index=True)
    gpu_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    name_en = Column(String(200), nullable=False)
    alias = Column(JSON, nullable=True)
    vendor = Column(JSON, nullable=False)
    form_factor = Column(String(50), nullable=True)
    architecture = Column(JSON, nullable=False)
    memory = Column(JSON, nullable=False)
    compute_performance = Column(JSON, nullable=False)
    hardware = Column(JSON, nullable=True)
    interconnect = Column(JSON, nullable=False)
    host_interface = Column(JSON, nullable=True)
    power = Column(JSON, nullable=True)
    physical_form_factor = Column(JSON, nullable=True)
    software_ecosystem = Column(JSON, nullable=True)
    pricing = Column(JSON, nullable=True)
    benchmarks = Column(JSON, nullable=True)
    data_sources = Column(JSON, nullable=True)
    meta_info = Column("metadata", JSON, nullable=True)
    status = Column(String(50), nullable=True)
    created_at = Column(String(50), nullable=True)
    updated_at = Column(String(50), nullable=True)
    version = Column(String(20), nullable=False, default="1.0")

    def __repr__(self):
        return f"<GPUModel(gpu_id='{self.gpu_id}', name='{self.name}')>"
