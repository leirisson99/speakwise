import contextlib
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from speakwise.application.dto.analyze_take import AnalyzeTakeInput
from speakwise.application.ports.transcriber import Transcricao
from speakwise.application.use_cases.analyze_take import (
    AnalyzeTake,
    AnalyzeTakePorts,
    AnalyzeTakeRules,
)
from speakwise.domain.entities.practice_text import PracticeText
from speakwise.domain.errors import (
    InvalidAudio,
    NoSpeechDetected,
    PracticeTextNotFound,
    SpeakwiseError,
    TakeTooLong,
)
from speakwise.domain.services.reference_comparator import ReferenceComparator
from speakwise.domain.services.speech_analyzer import SpeechAnalyzer
from speakwise.domain.value_objects.take_limits import TakeLimits
from tests.builders import palavras_em_sequencia
from tests.fakes import (
    FakeTranscriber,
    FixedClock,
    InMemoryAudioStorage,
    InMemorySessionRepository,
    InMemoryTextCatalog,
    SequentialIdGenerator,
)

CAFE = PracticeText(id="cafe", titulo="Café", conteudo="Eu gosto de café.")


@dataclass
class Cenario:
    caso_de_uso: AnalyzeTake
    transcritor: FakeTranscriber
    armazenamento: InMemoryAudioStorage = field(default_factory=InMemoryAudioStorage)
    sessoes: InMemorySessionRepository = field(default_factory=InMemorySessionRepository)


def montar(
    frase: str = "eu gosto de café",
    *,
    duracao_s: float = 2.0,
    erro: SpeakwiseError | None = None,
    limites: TakeLimits | None = None,
) -> Cenario:
    transcricao = Transcricao(tuple(palavras_em_sequencia(frase.split())), duracao_s)
    transcritor = FakeTranscriber(transcricao, erro)
    armazenamento = InMemoryAudioStorage()
    sessoes = InMemorySessionRepository()
    portas = AnalyzeTakePorts(
        transcriber=transcritor,
        audio_storage=armazenamento,
        sessions=sessoes,
        texts=InMemoryTextCatalog([CAFE]),
        clock=FixedClock(),
        ids=SequentialIdGenerator(),
    )
    regras = AnalyzeTakeRules(
        speech_analyzer=SpeechAnalyzer(),
        reference_comparator=ReferenceComparator(),
        limits=limites or TakeLimits(),
    )
    return Cenario(AnalyzeTake(portas, regras), transcritor, armazenamento, sessoes)


def entrada(texto_id: str | None = None) -> AnalyzeTakeInput:
    return AnalyzeTakeInput(audio=b"audio", extensao_audio=".webm", texto_id=texto_id)


def test_sessao_salva_tem_metricas_de_fala_e_clareza() -> None:
    cenario = montar()

    sessao = cenario.caso_de_uso.executar(entrada(texto_id="cafe"))

    assert sessao.id == "sessao-1"
    assert sessao.texto_id == "cafe"
    assert sessao.duracao_s == 2.0
    assert sessao.metricas_fala.ritmo_ppm > 0
    assert sessao.comparacao is not None
    assert sessao.comparacao.clareza == 1
    assert cenario.sessoes.buscar("sessao-1") == sessao


def test_transcreve_o_arquivo_que_o_armazenamento_guardou() -> None:
    cenario = montar()

    sessao = cenario.caso_de_uso.executar(entrada())

    assert cenario.transcritor.caminhos_recebidos == [Path(sessao.caminho_audio)]


def test_sem_texto_a_sessao_nao_tem_comparacao() -> None:
    cenario = montar()

    sessao = cenario.caso_de_uso.executar(entrada())

    assert sessao.texto_id is None
    assert sessao.comparacao is None


def test_texto_inexistente_lanca_erro() -> None:
    cenario = montar()

    with pytest.raises(PracticeTextNotFound):
        cenario.caso_de_uso.executar(entrada(texto_id="nao-existe"))


def test_texto_inexistente_nao_salva_audio_nem_sessao() -> None:
    cenario = montar()

    with contextlib.suppress(PracticeTextNotFound):
        cenario.caso_de_uso.executar(entrada(texto_id="nao-existe"))

    assert cenario.armazenamento.arquivos == {}
    assert cenario.armazenamento.removidos == []
    assert cenario.sessoes.sessoes == {}
    assert cenario.transcritor.caminhos_recebidos == []


@pytest.mark.parametrize("erro", [NoSpeechDetected("Sem fala."), InvalidAudio("Áudio inválido.")])
def test_falha_na_transcricao_nao_persiste_e_remove_o_audio(erro: SpeakwiseError) -> None:
    cenario = montar(erro=erro)

    with pytest.raises(type(erro)):
        cenario.caso_de_uso.executar(entrada())

    assert cenario.sessoes.sessoes == {}
    assert cenario.armazenamento.arquivos == {}
    assert len(cenario.armazenamento.removidos) == 1


def test_take_acima_do_limite_lanca_erro_e_remove_o_audio() -> None:
    cenario = montar(duracao_s=300.1, limites=TakeLimits(max_duracao_s=300.0))

    with pytest.raises(TakeTooLong):
        cenario.caso_de_uso.executar(entrada())

    assert cenario.sessoes.sessoes == {}
    assert cenario.armazenamento.arquivos == {}


def test_take_exatamente_no_limite_e_aceito() -> None:
    cenario = montar(duracao_s=300.0, limites=TakeLimits(max_duracao_s=300.0))

    sessao = cenario.caso_de_uso.executar(entrada())

    assert sessao.duracao_s == 300.0
