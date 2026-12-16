import pytest
from fastapi.testclient import TestClient

from speakwise.api.app import create_app
from speakwise.domain.errors import (
    InvalidAudio,
    InvalidValue,
    NoSpeechDetected,
    SpeakwiseError,
)
from speakwise.domain.value_objects.take_limits import TakeLimits
from speakwise.infrastructure.config import Settings
from tests.e2e.conftest import Dobles

AUDIO = {"audio": ("take.webm", b"audio", "audio/webm")}


@pytest.mark.parametrize(
    "erro_e_status",
    [
        (NoSpeechDetected("Sem fala."), 422),
        (InvalidAudio("Áudio inválido."), 415),
        (InvalidValue("Valor inválido."), 422),
    ],
)
def test_erro_do_transcritor_vira_o_status_esperado(
    client_com_dobles: TestClient, dobles: Dobles, erro_e_status: tuple[SpeakwiseError, int]
) -> None:
    erro, status = erro_e_status
    dobles.transcritor.erro = erro

    resposta = client_com_dobles.post("/sessions", files=AUDIO)

    assert resposta.status_code == status
    assert resposta.json() == {"erro": str(erro)}


def test_texto_inexistente_devolve_404(client_com_dobles: TestClient) -> None:
    resposta = client_com_dobles.post("/sessions", files=AUDIO, data={"texto_id": "nao-existe"})

    assert resposta.status_code == 404
    assert "erro" in resposta.json()


def test_take_acima_do_limite_devolve_422_e_nao_deixa_audio(
    settings: Settings, dobles: Dobles
) -> None:
    client = TestClient(create_app(settings, dobles.container(limites=TakeLimits(1.0))))

    resposta = client.post("/sessions", files=AUDIO)

    assert resposta.status_code == 422
    assert dobles.armazenamento.arquivos == {}
    assert dobles.sessoes.sessoes == {}


def test_parte_obrigatoria_ausente_devolve_422_com_erro(client_com_dobles: TestClient) -> None:
    resposta = client_com_dobles.post("/sessions", data={"texto_id": "cafe"})

    assert resposta.status_code == 422
    assert set(resposta.json()) == {"erro"}
    assert "audio" in resposta.json()["erro"]
