import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./leadops.db")
    frontend_origin: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
    auth_token_ttl_hours: int = int(os.getenv("AUTH_TOKEN_TTL_HOURS", "24"))
    auth_secret: str = os.getenv("AUTH_SECRET", "change-me-in-production")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    llm_provider: str = os.getenv("LLM_PROVIDER", "mock")
    azure_openai_api_key: str = os.getenv("AZURE_OPENAI_API_KEY", "")
    azure_openai_endpoint: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    azure_openai_api_version: str = os.getenv("AZURE_OPENAI_API_VERSION", "preview")
    azure_openai_deployment: str = os.getenv("AZURE_OPENAI_DEPLOYMENT", "")
    demo_user_email: str = os.getenv("DEMO_USER_EMAIL", "demo@leadops-suite.com")
    demo_user_password: str = os.getenv("DEMO_USER_PASSWORD", "DemoPass123!")
    demo_user_name: str = os.getenv("DEMO_USER_NAME", "LeadOps Demo")

    @property
    def use_openai(self) -> bool:
        return self.llm_provider.lower() == "openai" and bool(self.openai_api_key)

    @property
    def use_azure_openai(self) -> bool:
        return (
            self.llm_provider.lower() == "azure"
            and bool(self.azure_openai_api_key)
            and bool(self.azure_openai_endpoint)
            and bool(self.azure_openai_deployment)
        )


settings = Settings()
