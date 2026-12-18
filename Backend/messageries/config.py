from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

from Backend.config import ROOT


class RabbitSettings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=(Path(__file__).with_name(".env"), ROOT / ".env"),
        extra="ignore"
    )

    rabbitmq_host: str = "localhost"
    rabbitmq_port: int = 5672
    rabbitmq_queue: str = "notifications_messages"


class Settings(RabbitSettings):
    messagerie_demo: bool = False