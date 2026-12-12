import os
from dataclasses import dataclass

@dataclass
class PipelineConfig:
    mode: str = os.getenv("PIPELINE_MODE", "local")  # local | mysql
    raw_dir: str = os.getenv("RAW_DIR", "../data/raw")
    sqlite_path: str = os.getenv("SQLITE_PATH", "../data/orderflow_local.db")
    mysql_host: str = os.getenv("MYSQL_HOST", "localhost")
    mysql_port: int = int(os.getenv("MYSQL_PORT", "3306"))
    mysql_user: str = os.getenv("MYSQL_USER", "de_user")
    mysql_password: str = os.getenv("MYSQL_PASSWORD", "de_password")
    mysql_database: str = os.getenv("MYSQL_DATABASE", "orderflow_dw")
    aws_region: str = os.getenv("AWS_REGION", "ap-south-1")
