from pathlib import Path

import pytest

from speakwise.infrastructure.config import Settings

ENV_EXAMPLE = Path(__file__).resolve().parents[3] / ".env.example"


@pytest.fixture(autouse=True)
def ambiente_limpo(monkeypatch: pytest.MonkeyPatch) -> None:
    for campo in Settings.model_fields:
        monkeypatch.delenv(campo.upper(), raising=False)


def test_chave_do_openrouter_vem_vazia_por_padrao() -> None:
    settings = Settings(_env_file=None)

    assert settings.openrouter_api_key.get_secret_value() == ""


def test_padroes_batem_com_o_env_example() -> None:
    do_exemplo = Settings(_env_file=ENV_EXAMPLE)

    assert do_exemplo == Settings(_env_file=None)


def test_le_valores_das_variaveis_de_ambiente(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "chave-de-teste")
    monkeypatch.setenv("OPENROUTER_MODEL", "outro/modelo")
    monkeypatch.setenv("AUDIO_STORAGE_DIR", "/tmp/audios")

    settings = Settings(_env_file=None)

    assert settings.openrouter_api_key.get_secret_value() == "chave-de-teste"
    assert settings.openrouter_model == "outro/modelo"
    assert settings.audio_storage_dir == Path("/tmp/audios")


def test_ignora_variaveis_desconhecidas_do_env(tmp_path: Path) -> None:
    arquivo = tmp_path / ".env"
    arquivo.write_text("VARIAVEL_FUTURA=1\nWHISPER_MODEL=tiny\n")

    settings = Settings(_env_file=arquivo)

    assert settings.whisper_model == "tiny"


def test_nao_expoe_a_chave_na_representacao(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "segredo")

    assert "segredo" not in repr(Settings(_env_file=None))


def test_sqlite_path_de_url_relativa() -> None:
    settings = Settings(_env_file=None, database_url="sqlite:///data/speakwise.db")

    assert settings.sqlite_path == Path("data/speakwise.db")


def test_sqlite_path_de_url_absoluta() -> None:
    settings = Settings(_env_file=None, database_url="sqlite:////var/dados/speakwise.db")

    assert settings.sqlite_path == Path("/var/dados/speakwise.db")


def test_sqlite_path_rejeita_outro_banco() -> None:
    settings = Settings(_env_file=None, database_url="postgresql://localhost/speakwise")

    with pytest.raises(ValueError, match="sqlite"):
        _ = settings.sqlite_path


def test_limite_de_audio_padrao_e_25_mb() -> None:
    assert Settings(_env_file=None).max_audio_mb == 25
