from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class RabbitSettings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=Path(__file__).with_name(".env"),
        extra="ignore"
    )

    rabbitmq_host: str = "localhost"
    rabbitmq_port: int = 5672
    rabbitmq_queue: str = "notifications_messages"


class Settings(RabbitSettings):
    database_url: str
    database_host: str | None = None
    messagerie_demo: bool = False