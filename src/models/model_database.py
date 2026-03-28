"""模型数据库管理器

提供模型的CRUD操作和查询功能。
"""

from typing import List, Dict, Optional, Any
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
import os

Base = declarative_base()


# 获取项目根目录
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DB_PATH = os.path.join(DATA_DIR, "gpu_calculator.db")


class ModelModel(Base):
    """模型数据库模型"""

    __tablename__ = "models"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    name_en = Column(String(200), nullable=False)
    alias = Column(JSON, nullable=True)
    family = Column(String(50), nullable=False)
    model_type = Column(String(50), nullable=False)
    architecture = Column(String(100), nullable=True)
    parameters_billion = Column(Float, nullable=False)
    hyperparameters = Column(JSON, nullable=True)
    performance = Column(JSON, nullable=True)
    training_config = Column(JSON, nullable=True)
    resource_requirements = Column(JSON, nullable=True)
    external_ids = Column(JSON, nullable=True)
    data_sources = Column(JSON, nullable=True)
    metadata = Column(JSON, nullable=True)
    created_at = Column(String(50), nullable=True)
    updated_at = Column(String(50), nullable=True)
    version = Column(String(20), nullable=False, default="1.0")

    def __repr__(self):
        return f"<ModelModel(model_id='{self.model_id}', name='{self.name}')>"


class ModelManager:
    """模型数据库管理器"""

    def __init__(self, db_session=None):
        self.session = db_session or SessionLocal()

    def get_all_models(self) -> List[ModelModel]:
        """获取所有模型"""
        return self.session.query(ModelModel).all()

    def get_model_by_id(self, model_id: str) -> Optional[ModelModel]:
        """根据ID获取模型"""
        return (
            self.session.query(ModelModel)
            .filter(ModelModel.model_id == model_id)
            .first()
        )

    def search_models(self, **filters) -> List[ModelModel]:
        """搜索模型"""
        query = self.session.query(ModelModel)

        if "family" in filters:
            query = query.filter(ModelModel.family == filters["family"])
        if "model_type" in filters:
            query = query.filter(ModelModel.model_type == filters["model_type"])
        if "min_parameters_billion" in filters:
            query = query.filter(
                ModelModel.parameters_billion >= filters["min_parameters_billion"]
            )
        if "max_parameters_billion" in filters:
            query = query.filter(
                ModelModel.parameters_billion <= filters["max_parameters_billion"]
            )

        return query.all()

    def compare_models(self, model_ids: List[str]) -> Dict[str, ModelModel]:
        """对比多个模型"""
        return {model_id: self.get_model_by_id(model_id) for model_id in model_ids}

    def create_model(self, model_data: dict) -> ModelModel:
        """创建新模型"""
        model = ModelModel(**model_data)
        self.session.add(model)
        self.session.commit()
        return model

    def update_model(self, model_id: str, update_data: dict) -> Optional[ModelModel]:
        """更新模型信息"""
        model = self.get_model_by_id(model_id)
        if model:
            for key, value in update_data.items():
                if hasattr(model, key):
                    setattr(model, key, value)
            self.session.commit()
        return model

    def delete_model(self, model_id: str) -> bool:
        """删除模型"""
        model = self.get_model_by_id(model_id)
        if model:
            self.session.delete(model)
            self.session.commit()
            return True
        return False

    def get_families(self) -> List[Dict]:
        """获取所有模型系列"""
        models = self.get_all_models()
        families = {}
        for model in models:
            if model.family not in families:
                families[model.family] = {"family": model.family, "count": 1}
            else:
                families[model.family]["count"] += 1
        return list(families.values())

    def get_models_by_family(self, family: str) -> List[ModelModel]:
        """根据系列获取模型"""
        return self.session.query(ModelModel).filter(ModelModel.family == family).all()

    def close(self):
        """关闭数据库会话"""
        self.session.close()


# 数据库引擎
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
