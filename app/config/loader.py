import os
import yaml
from pydantic import BaseModel
from typing import Dict, List
from functools import lru_cache

class TaskConfig(BaseModel):
    labels: List[str]
    prompt_template: str

class Settings(BaseModel):
    provider: str
    tasks: Dict[str, TaskConfig]

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    path = os.getenv("APP_CONFIG_PATH", "config/config.yaml")
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return Settings(**data)
