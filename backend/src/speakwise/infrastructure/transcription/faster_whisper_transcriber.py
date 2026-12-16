import threading
from collections.abc import Callable, Collection, Iterable, Sequence
from pathlib import Path
from typing import Any, Protocol

import numpy as np
from av.error import FFmpegError
from faster_whisper import WhisperModel, decode_audio
from numpy.typing import NDArray

from speakwise.application.ports.transcriber import Transcricao
from speakwise.domain.errors import InvalidAudio, NoSpeechDetected
from speakwise.domain.value_objects.speech_config import SpeechConfig
from speakwise.domain.value_objects.word import Word
from speakwise.infrastructure.config import Settings

TAXA_AMOSTRAGEM_HZ = 16_000


class _PalavraDoModelo(Protocol):
    word: str
    start: float
    end: float
    probability: float


class _SegmentoDoModelo(Protocol):
    words: Sequence[_PalavraDoModelo] | None


class SpeechModel(Protocol):
    """O pedaço de `WhisperModel` que usamos; permite trocar por um modelo falso nos testes."""

    def transcribe(
        self, audio: NDArray[np.float32], **opcoes: Any
    ) -> tuple[Iterable[_SegmentoDoModelo], Any]: ...


def decodificar_audio(caminho: Path) -> NDArray[np.float32]:
    try:
        audio: NDArray[np.float32] = decode_audio(str(caminho))
    except FFmpegError as erro:
        raise InvalidAudio("O arquivo enviado não é um áudio legível.") from erro
    return audio


def montar_prompt(vicios: Collection[str]) -> str:
    # Sem este prompt o Whisper tende a "limpar" hesitações como "hum" e "né", e perderíamos
    # justamente o que o Speakwise mede. Ordenar mantém a chamada reproduzível.
    if not vicios:
        return ""
    return "Transcrição fiel, com hesitações: " + ", ".join(sorted(vicios)) + "."


class FasterWhisperTranscriber:
    def __init__(self, model_loader: Callable[[], SpeechModel], vicios: Collection[str]) -> None:
        self._model_loader = model_loader
        self._vicios = vicios
        self._modelo: SpeechModel | None = None
        # Rotas rodam em threads: a trava evita carregar o modelo duas vezes e usá-lo em paralelo.
        self._trava = threading.Lock()

    def transcrever(self, caminho_audio: Path) -> Transcricao:
        audio = decodificar_audio(caminho_audio)
        with self._trava:
            segmentos, _ = self._modelo_carregado().transcribe(
                audio,
                language="pt",
                word_timestamps=True,
                initial_prompt=montar_prompt(self._vicios),
                vad_filter=True,
            )
            palavras = tuple(self._palavras(segmentos))
        if not palavras:
            raise NoSpeechDetected("Não foi possível ouvir fala no áudio.")
        return Transcricao(palavras=palavras, duracao_s=len(audio) / TAXA_AMOSTRAGEM_HZ)

    def _modelo_carregado(self) -> SpeechModel:
        if self._modelo is None:
            self._modelo = self._model_loader()
        return self._modelo

    @staticmethod
    def _palavras(segmentos: Iterable[_SegmentoDoModelo]) -> Iterable[Word]:
        for segmento in segmentos:
            for palavra in segmento.words or ():
                texto = palavra.word.strip()
                if texto:
                    confianca = min(1.0, max(0.0, palavra.probability))
                    yield Word(texto, palavra.start, palavra.end, confianca)


def build_whisper_transcriber(
    settings: Settings,
    config: SpeechConfig,
    model_class: Callable[..., SpeechModel] = WhisperModel,
) -> FasterWhisperTranscriber:
    def carregar() -> SpeechModel:
        return model_class(
            settings.whisper_model, device="cpu", compute_type=settings.whisper_compute_type
        )

    return FasterWhisperTranscriber(carregar, config.vicios)
