"""Environment-backed provider configuration for hybrid Cloud (Gemini) + Local (Ollama) inference."""

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings


class ProviderSettings(BaseSettings):
    gemini_api_key: SecretStr = Field(default=SecretStr(""), alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-3.1-flash-lite", alias="GEMINI_MODEL")
    gemini_timeout_seconds: float = Field(default=30.0, alias="GEMINI_TIMEOUT_SECONDS")
    sim_cloud_enabled: bool = Field(default=False, alias="SIM_CLOUD_ENABLED")
    sim_default_provider: str = Field(default="local", alias="SIM_DEFAULT_PROVIDER")
    ollama_model: str = Field(default="qwen2.5:3b", alias="OLLAMA_MODEL")
    shield_local_only: bool = Field(default=True, alias="SHIELD_LOCAL_ONLY")
    shield_cloud_enabled: bool = Field(default=False, alias="SHIELD_CLOUD_ENABLED")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
        "populate_by_name": True,
    }

    @property
    def is_gemini_configured(self) -> bool:
        return bool(self.gemini_api_key.get_secret_value().strip())

    def sanitized_summary(self) -> dict:
        """Return safe non-secret summary; never includes GEMINI_API_KEY."""
        return {
            "gemini_configured": self.is_gemini_configured,
            "gemini_model": self.gemini_model,
            "gemini_timeout_seconds": self.gemini_timeout_seconds,
            "cloud_enabled": self.sim_cloud_enabled,
            "default_provider": "cloud" if (self.sim_default_provider == "cloud" and self.sim_cloud_enabled) else "local",
            "ollama_model": self.ollama_model,
            "shield_local_only": True,  # Enforced regardless of env override
        }


provider_settings = ProviderSettings()
