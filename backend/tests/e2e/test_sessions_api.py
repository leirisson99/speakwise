from fastapi.testclient import TestClient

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
