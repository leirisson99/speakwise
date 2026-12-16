from pathlib import Path

import pytest

from speakwise.application.ports.transcriber import Transcriber, Transcricao
from speakwise.domain.errors import InvalidValue, NoSpeechDetected
from tests.builders import palavras_em_sequencia
from tests.fakes import FakeTranscriber


def test_devolve_as_palavras_configuradas() -> None:
    palavras = tuple(palavras_em_sequencia(["bom", "dia"]))
    transcritor: Transcriber = FakeTranscriber(Transcricao(palavras=palavras, duracao_s=1.0))

    resultado = transcritor.transcrever(Path("qualquer.webm"))

    assert resultado.palavras == palavras
    assert resultado.duracao_s == 1.0


def test_lanca_o_erro_configurado() -> None:
    transcritor = FakeTranscriber(erro=NoSpeechDetected("Sem fala."))

    with pytest.raises(NoSpeechDetected):
        transcritor.transcrever(Path("silencio.webm"))


def test_registra_os_caminhos_recebidos() -> None:
    transcritor = FakeTranscriber(Transcricao(palavras=(), duracao_s=0.0))

    transcritor.transcrever(Path("a.webm"))

    assert transcritor.caminhos_recebidos == [Path("a.webm")]


def test_transcricao_rejeita_duracao_negativa() -> None:
    with pytest.raises(InvalidValue):
        Transcricao(palavras=(), duracao_s=-1.0)
