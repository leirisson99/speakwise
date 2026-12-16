from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# O .env fica na raiz do repositório; caminho calculado a partir deste arquivo
# para funcionar qualquer que seja o diretório de onde o uvicorn é iniciado.
REPO_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=REPO_ROOT / ".env", extra="ignore")

    openrouter_api_key: SecretStr = SecretStr("")
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "anthropic/claude-sonnet-4.5"
    whisper_model: str = "small"
    whisper_compute_type: str = "int8"
    database_url: str = "sqlite:///data/speakwise.db"
    audio_storage_dir: Path = Path("data/audio")
    frontend_origin: str = "http://localhost:3000"
    texts_file: Path = Path("textos/textos.json")
    max_take_seconds: float = 300.0
    max_audio_mb: int = 25

    @property
    def sqlite_path(self) -> Path:
        prefixo = "sqlite:///"
        if not self.database_url.startswith(prefixo):
            raise ValueError("Só há suporte a banco sqlite (sqlite:///caminho).")
        return Path(self.database_url.removeprefix(prefixo))
