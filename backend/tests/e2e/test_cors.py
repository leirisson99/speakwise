from fastapi.testclient import TestClient

ORIGEM_PERMITIDA = "http://localhost:3000"


def test_libera_a_origem_configurada(client: TestClient) -> None:
    resposta = client.get("/health", headers={"Origin": ORIGEM_PERMITIDA})

    assert resposta.headers["access-control-allow-origin"] == ORIGEM_PERMITIDA


def test_nao_libera_outra_origem(client: TestClient) -> None:
    resposta = client.get("/health", headers={"Origin": "http://site-qualquer.test"})

    assert "access-control-allow-origin" not in resposta.headers


def test_responde_ao_preflight_da_origem_configurada(client: TestClient) -> None:
    resposta = client.options(
        "/health",
        headers={
            "Origin": ORIGEM_PERMITIDA,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert resposta.status_code == 200
    assert resposta.headers["access-control-allow-origin"] == ORIGEM_PERMITIDA
