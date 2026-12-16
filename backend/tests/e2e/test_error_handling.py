import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from speakwise.api.app import create_app
from speakwise.api.error_handlers import STATUS_POR_ERRO
from speakwise.domain.errors import SpeakwiseError
from speakwise.infrastructure.config import Settings


class FakeDomainError(SpeakwiseError):
    pass


class FakeSpecificError(FakeDomainError):
    pass


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    app = create_app(settings)

    @app.get("/erro")
    def erro() -> None:
        raise FakeDomainError("Algo deu errado")

    @app.get("/sub-erro")
    def sub_erro() -> None:
        raise FakeSpecificError("Algo mais específico")

    return app


def test_erro_de_dominio_vira_status_mapeado_com_corpo_erro(
    app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(STATUS_POR_ERRO, FakeDomainError, 422)

    resposta = TestClient(app).get("/erro")

    assert resposta.status_code == 422
    assert resposta.json() == {"erro": "Algo deu errado"}


def test_subclasse_herda_o_status_do_erro_pai(
    app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(STATUS_POR_ERRO, FakeDomainError, 404)

    resposta = TestClient(app).get("/sub-erro")

    assert resposta.status_code == 404


def test_erro_sem_mapeamento_vira_500(app: FastAPI) -> None:
    resposta = TestClient(app).get("/erro")

    assert resposta.status_code == 500
    assert resposta.json() == {"erro": "Algo deu errado"}
