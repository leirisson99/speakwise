from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from speakwise.api.app import create_app
from speakwise.api.dependencies import build_container
from speakwise.application.ports.transcriber import Transcricao
from speakwise.domain.errors import NoSpeechDetected
from speakwise.infrastructure.config import Settings
from tests.builders import palavras_em_sequencia
from tests.fakes import FakeTranscriber

TEXTOS = Path(__file__).resolve().parents[2] / "textos" / "textos.json"
AUDIO = {"audio": ("take.webm", b"conteudo-do-audio", "audio/webm")}


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        _env_file=None,
        database_url=f"sqlite:///{tmp_path}/dados/speakwise.db",
        audio_storage_dir=tmp_path / "dados" / "audio",
        texts_file=TEXTOS,
    )


def app_com(settings: Settings, transcritor: FakeTranscriber) -> TestClient:
    return TestClient(create_app(settings, build_container(settings, transcriber=transcritor)))


def transcritor_de(frase: str) -> FakeTranscriber:
    return FakeTranscriber(Transcricao(tuple(palavras_em_sequencia(frase.split())), 12.0))


def test_post_e_get_usam_sqlite_e_audio_reais(settings: Settings, tmp_path: Path) -> None:
    client = app_com(settings, transcritor_de("olá eu me chamo ana né"))

    criada = client.post("/sessions", files=AUDIO, data={"texto_id": "apresentacao-pessoal"})

    assert criada.status_code == 201
    corpo = criada.json()
    assert corpo["vicios"] == [{"termo": "né", "quantidade": 1}]
    assert corpo["clareza"] is not None and corpo["clareza"] < 1
    arquivos = list((tmp_path / "dados" / "audio").iterdir())
    assert [a.read_bytes() for a in arquivos] == [b"conteudo-do-audio"]
    assert client.get(f"/sessions/{corpo['id']}").json() == corpo


def test_a_sessao_sobrevive_a_um_novo_app(settings: Settings) -> None:
    primeiro = app_com(settings, transcritor_de("bom dia"))
    id_sessao = primeiro.post("/sessions", files=AUDIO).json()["id"]

    segundo = app_com(settings, transcritor_de("outra coisa"))

    assert segundo.get(f"/sessions/{id_sessao}").status_code == 200


def test_falha_na_transcricao_nao_deixa_audio_nem_sessao(
    settings: Settings, tmp_path: Path
) -> None:
    client = app_com(settings, FakeTranscriber(erro=NoSpeechDetected("Sem fala.")))

    resposta = client.post("/sessions", files=AUDIO)

    assert resposta.status_code == 422
    assert list((tmp_path / "dados" / "audio").iterdir()) == []
