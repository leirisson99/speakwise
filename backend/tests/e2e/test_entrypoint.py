from fastapi.testclient import TestClient

from speakwise.api.main import app


def test_ponto_de_entrada_do_uvicorn_serve_o_health() -> None:
    resposta = TestClient(app).get("/health")

    assert resposta.status_code == 200
