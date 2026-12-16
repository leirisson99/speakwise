import json

import pytest
from fastapi.testclient import TestClient

from speakwise.api.app import create_app
from speakwise.infrastructure.config import Settings
from tests.e2e.conftest import Dobles

AUDIO = {"audio": ("take.webm", b"bytes-do-audio", "audio/webm")}


def test_envio_valido_devolve_201_com_metricas(client_com_dobles: TestClient) -> None:
    resposta = client_com_dobles.post("/sessions", files=AUDIO, data={"texto_id": "cafe"})

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["id"] == "sessao-1"
    assert corpo["texto_id"] == "cafe"
    assert corpo["duracao_s"] == 2.0
    assert corpo["ritmo_ppm"] > 0
    assert corpo["vicios"] == []
    assert corpo["total_vicios"] == 0
    assert corpo["clareza"] == 1.0
    assert corpo["wer"] == 0.0
    assert corpo["trocas"] == corpo["omissoes"] == corpo["insercoes"] == []
    assert corpo["amostras_corporais"] == []


def test_sem_texto_a_comparacao_vem_nula(client_com_dobles: TestClient) -> None:
    corpo = client_com_dobles.post("/sessions", files=AUDIO).json()

    assert corpo["texto_id"] is None
    assert corpo["clareza"] is None
    assert corpo["wer"] is None
    assert corpo["trocas"] is None


def test_o_audio_enviado_chega_ao_armazenamento(
    client_com_dobles: TestClient, dobles: Dobles
) -> None:
    client_com_dobles.post("/sessions", files=AUDIO)

    assert list(dobles.armazenamento.arquivos.values()) == [b"bytes-do-audio"]
    assert [c.suffix for c in dobles.armazenamento.arquivos] == [".webm"]


def corpo_json(**ajustes: float) -> str:
    amostra = {
        "segundo": 0,
        "contato_visual": 0.8,
        "cabeca_baixa": 0.1,
        "maos_visiveis": 0.5,
        "gestos": 0.3,
        "postura": 0.9,
        "sorriso": 0.2,
    }
    return json.dumps([{**amostra, **ajustes}, {**amostra, "segundo": 1}])


def test_corpo_valido_e_guardado_na_sessao(client_com_dobles: TestClient, dobles: Dobles) -> None:
    resposta = client_com_dobles.post("/sessions", files=AUDIO, data={"corpo": corpo_json()})

    assert resposta.status_code == 201
    assert [a["segundo"] for a in resposta.json()["amostras_corporais"]] == [0, 1]
    assert len(dobles.sessoes.sessoes["sessao-1"].amostras_corporais) == 2


@pytest.mark.parametrize("campo", ["contato_visual", "cabeca_baixa", "gestos", "sorriso"])
def test_proporcao_fora_de_0_a_1_devolve_422(client_com_dobles: TestClient, campo: str) -> None:
    resposta = client_com_dobles.post(
        "/sessions", files=AUDIO, data={"corpo": corpo_json(**{campo: 1.5})}
    )

    assert resposta.status_code == 422
    assert "erro" in resposta.json()


@pytest.mark.parametrize(
    "corpo", ["isto não é json", "{}", '[{"segundo": 0}]', '[{"segundo": -1}]']
)
def test_corpo_malformado_ou_incompleto_devolve_422(
    client_com_dobles: TestClient, dobles: Dobles, corpo: str
) -> None:
    resposta = client_com_dobles.post("/sessions", files=AUDIO, data={"corpo": corpo})

    assert resposta.status_code == 422
    assert dobles.sessoes.sessoes == {}
    assert dobles.armazenamento.arquivos == {}


def test_campos_extras_do_corpo_sao_ignorados(client_com_dobles: TestClient) -> None:
    amostras = json.loads(corpo_json())
    amostras[0]["semRosto"] = True

    resposta = client_com_dobles.post(
        "/sessions", files=AUDIO, data={"corpo": json.dumps(amostras)}
    )

    assert resposta.status_code == 201


def test_corpo_vazio_equivale_a_sem_corpo(client_com_dobles: TestClient) -> None:
    resposta = client_com_dobles.post("/sessions", files=AUDIO, data={"corpo": ""})

    assert resposta.status_code == 201
    assert resposta.json()["amostras_corporais"] == []


@pytest.mark.parametrize(
    "tipo", ["video/webm", "video/mp4", "text/plain", "application/octet-stream", ""]
)
def test_arquivo_que_nao_e_audio_devolve_415(
    client_com_dobles: TestClient, dobles: Dobles, tipo: str
) -> None:
    resposta = client_com_dobles.post("/sessions", files={"audio": ("x.bin", b"dados", tipo)})

    assert resposta.status_code == 415
    assert "erro" in resposta.json()
    assert dobles.armazenamento.arquivos == {}
    assert dobles.sessoes.sessoes == {}


def test_tipo_audio_webm_com_codec_e_aceito(client_com_dobles: TestClient) -> None:
    arquivo = {"audio": ("take.webm", b"dados", "audio/webm;codecs=opus")}

    resposta = client_com_dobles.post("/sessions", files=arquivo)

    assert resposta.status_code == 201


def client_com_limite(settings: Settings, dobles: Dobles, limite_bytes: int) -> TestClient:
    return TestClient(create_app(settings, dobles.container(max_audio_bytes=limite_bytes)))


def test_upload_acima_do_limite_devolve_413_e_nao_grava(settings: Settings, dobles: Dobles) -> None:
    client = client_com_limite(settings, dobles, limite_bytes=10)

    resposta = client.post("/sessions", files={"audio": ("t.webm", b"x" * 11, "audio/webm")})

    assert resposta.status_code == 413
    assert "erro" in resposta.json()
    assert dobles.armazenamento.arquivos == {}
    assert dobles.sessoes.sessoes == {}


def test_upload_no_limite_e_aceito(settings: Settings, dobles: Dobles) -> None:
    client = client_com_limite(settings, dobles, limite_bytes=10)

    resposta = client.post("/sessions", files={"audio": ("t.webm", b"x" * 10, "audio/webm")})

    assert resposta.status_code == 201


def test_get_devolve_a_mesma_sessao_criada(client_com_dobles: TestClient) -> None:
    criada = client_com_dobles.post("/sessions", files=AUDIO, data={"texto_id": "cafe"}).json()

    resposta = client_com_dobles.get(f"/sessions/{criada['id']}")

    assert resposta.status_code == 200
    assert resposta.json() == criada


def test_get_de_sessao_inexistente_devolve_404_com_erro(client_com_dobles: TestClient) -> None:
    resposta = client_com_dobles.get("/sessions/nao-existe")

    assert resposta.status_code == 404
    assert resposta.json() == {"erro": "Sessão não encontrada."}
