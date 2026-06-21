from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    use_openai: bool
    openai_api_key: str
    openai_model: str
    host: str
    port: int


def load_settings() -> Settings:
    return Settings(
        use_openai=os.getenv("AUTO_AGENT_USE_OPENAI", "0") == "1",
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        host=os.getenv("AUTO_AGENT_HOST", "127.0.0.1"),
        port=int(os.getenv("AUTO_AGENT_PORT", os.getenv("PORT", "8765"))),
    )
