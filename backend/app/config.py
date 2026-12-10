"""Configuration. Every secret comes from the environment, never from code."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # E3: BearcatsGPT
    bearcatsgpt_api_key: str = ""
    bearcatsgpt_base_url: str = "https://apim-azr-ue2-bgpt-prd-ucin.azure-api.net"
    bearcatsgpt_deployment: str = "gpt-5.4-ptu"
    bearcatsgpt_api_version: str = "2025-04-01-preview"
    bearcatsgpt_timeout_seconds: float = 20.0

    adaptive_enabled: bool = True

    # C7
    database_url: str = "sqlite+pysqlite:///./reframe.db"

    # Session rules. C3 enforces these; the model never decides when a session ends.
    turn_limit: int = 8
    max_followups_per_area: int = 2

    @property
    def chat_completions_url(self) -> str:
        return (
            f"{self.bearcatsgpt_base_url.rstrip('/')}"
            f"/openai/deployments/{self.bearcatsgpt_deployment}"
            f"/chat/completions?api-version={self.bearcatsgpt_api_version}"
        )

    @property
    def e3_configured(self) -> bool:
        return bool(self.bearcatsgpt_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
