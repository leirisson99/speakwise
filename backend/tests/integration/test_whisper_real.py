"""Whisper de verdade, com o modelo `base` que já fica no cache local (sem baixar nada)."""

from functools import partial
from pathlib import Path

import pytest
from faster_whisper import WhisperModel

from speakwise.application.ports.transcriber import Transcriber
from speakwise.domain.errors import NoSpeechDetected
from speakwise.domain.services.reference_comparator import ReferenceComparator
from speakwise.domain.value_objects.speech_config import SpeechConfig
from speakwise.infrastructure.config import Settings
from speakwise.infrastructure.transcription.faster_whisper_transcriber import (
    build_whisper_transcriber,
)
from tests.audio_fixtures import escrever_wav_de_silencio

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
FALA = FIXTURES / "fala_curta.webm"
FRASE = FIXTURES / "fala_curta.txt"
SEM_FIXTURE = pytest.mark.skipif(
    not (FALA.exists() and FRASE.exists()),
    reason="falta tests/fixtures/fala_curta.webm e fala_curta.txt (gravação de ~5 s do usuário)",
)

pytestmark = [pytest.mark.integration, pytest.mark.whisper]


@pytest.fixture(scope="module")
def transcritor() -> Transcriber:
    modelo_local = partial(WhisperModel, local_files_only=True)
    settings = Settings(_env_file=None, whisper_model="base", whisper_compute_type="int8")
    return build_whisper_transcriber(settings, SpeechConfig(), modelo_local)


def test_silencio_gerado_por_codigo_lanca_no_speech_detected(
    transcritor: Transcriber, tmp_path: Path
) -> None:
    silencio = escrever_wav_de_silencio(tmp_path / "silencio.wav", segundos=3.0)

    with pytest.raises(NoSpeechDetected):
        transcritor.transcrever(silencio)


@SEM_FIXTURE
def test_fala_curta_devolve_palavras_com_tempos_validos(transcritor: Transcriber) -> None:
    resultado = transcritor.transcrever(FALA)

    assert resultado.palavras
    assert resultado.duracao_s > 0
    assert all(p.inicio_s <= p.fim_s and 0 <= p.confianca <= 1 for p in resultado.palavras)


@SEM_FIXTURE
def test_fala_curta_contem_a_frase_esperada(transcritor: Transcriber) -> None:
    resultado = transcritor.transcrever(FALA)

    comparacao = ReferenceComparator().comparar(FRASE.read_text(), resultado.palavras)

    assert comparacao.wer <= 0.3
