from pathlib import Path

from fastapi.testclient import TestClient

from speakwise.api.app import create_app
from speakwise.infrastructure.config import Settings

TEXTOS_VERSIONADOS = Path(__file__).resolve().parents[2] / "textos" / "textos.json"


def test_lista_os_textos_do_catalogo(client_com_dobles: TestClient) -> None:
    resposta = client_com_dobles.get("/textos")

    assert resposta.status_code == 200
    assert resposta.json() == [{"id": "cafe", "titulo": "Café", "conteudo": "Eu gosto de café."}]


def test_health_nao_cria_o_conteiner_real(tmp_path: Path) -> None:
    settings = Settings(
        _env_file=None,
        database_url=f"sqlite:///{tmp_path}/dados/speakwise.db",
        audio_storage_dir=tmp_path / "dados" / "audio",
    )

    resposta = TestClient(create_app(settings)).get("/health")

    assert resposta.status_code == 200
    assert not (tmp_path / "dados").exists()


def test_conteiner_real_serve_os_textos_versionados(tmp_path: Path) -> None:
    settings = Settings(
        _env_file=None,
        database_url=f"sqlite:///{tmp_path}/speakwise.db",
        audio_storage_dir=tmp_path / "audio",
        texts_file=TEXTOS_VERSIONADOS,
    )

    resposta = TestClient(create_app(settings)).get("/textos")

    assert resposta.status_code == 200
    assert len(resposta.json()) >= 3
