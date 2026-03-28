"""配置管理模块

支持从环境变量和配置文件中读取配置。
优先级：环境变量 > 配置文件 > 默认值
"""

import os
from pathlib import Path
from typing import Optional


class DatabaseConfig:
    """数据库配置"""

    def __init__(self):
        # 数据库类型（sqlite/postgresql/mysql）
        self.db_type = os.getenv("GPU_CALC_DB_TYPE", "sqlite")

        # SQLite配置
        self.db_path = os.getenv(
            "GPU_CALC_DB_PATH",
            str(self._get_default_db_path())
        )

        # PostgreSQL配置（如果使用PostgreSQL）
        self.postgres_host = os.getenv("GPU_CALC_POSTGRES_HOST", "localhost")
        self.postgres_port = int(os.getenv("GPU_CALC_POSTGRES_PORT", "5432"))
        self.postgres_user = os.getenv("GPU_CALC_POSTGRES_USER", "gpu_calc")
        self.postgres_password = os.getenv("GPU_CALC_POSTGRES_PASSWORD", "")
        self.postgres_database = os.getenv("GPU_CALC_POSTGRES_DATABASE", "gpu_calculator")

        # 数据库连接配置
        self.echo = os.getenv("GPU_CALC_DB_ECHO", "false").lower() == "true"

    def _get_default_db_path(self) -> Path:
        """获取默认SQLite数据库路径"""
        # 获取项目根目录（向上查找3层）
        current_dir = Path(__file__).resolve().parent
        project_root = current_dir.parent.parent.parent
        data_dir = project_root / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir / "gpu_calculator.db"

    def get_database_url(self) -> str:
        """获取数据库连接URL"""
        if self.db_type == "sqlite":
            return f"sqlite:///{self.db_path}"
        elif self.db_type == "postgresql":
            return (
                f"postgresql://{self.postgres_user}:{self.postgres_password}"
                f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_database}"
            )
        else:
            raise ValueError(f"不支持的数据库类型: {self.db_type}")


class AppConfig:
    """应用配置"""

    def __init__(self):
        # API配置
        self.api_host = os.getenv("GPU_CALC_API_HOST", "0.0.0.0")
        self.api_port = int(os.getenv("GPU_CALC_API_PORT", "8000"))
        self.api_reload = os.getenv("GPU_CALC_API_RELOAD", "false").lower() == "true"

        # 日志配置
        self.log_level = os.getenv("GPU_CALC_LOG_LEVEL", "INFO")

        # CORS配置
        self.cors_origins = os.getenv(
            "GPU_CALC_CORS_ORIGINS",
            "*"
        ).split(",")

    def get_api_config(self) -> dict:
        """获取API配置字典"""
        return {
            "host": self.api_host,
            "port": self.api_port,
            "reload": self.api_reload,
        }


# 全局配置实例
db_config = DatabaseConfig()
app_config = AppConfig()


__all__ = ["DatabaseConfig", "AppConfig", "db_config", "app_config"]
