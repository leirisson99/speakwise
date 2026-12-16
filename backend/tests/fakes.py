from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from speakwise.application.ports.transcriber import Transcricao
from speakwise.domain.errors import SpeakwiseError


class FakeTranscriber:
    def __init__(
        self, transcricao: Transcricao | None = None, erro: SpeakwiseError | None = None
    ) -> None:
        self._transcricao = transcricao
        self._erro = erro
        self.caminhos_recebidos: list[Path] = []

    def transcrever(self, caminho_audio: Path) -> Transcricao:
        self.caminhos_recebidos.append(caminho_audio)
        if self._erro is not None:
            raise self._erro
        assert self._transcricao is not None, "configure uma transcrição ou um erro"
        return self._transcricao


@dataclass(frozen=True)
class FakeWhisperWord:
    word: str
    start: float
    end: float
    probability: float


@dataclass(frozen=True)
class FakeWhisperSegment:
    words: tuple[FakeWhisperWord, ...] | None


class FakeSpeechModel:
    """Modelo do Whisper falso: devolve segmentos fixos e guarda como foi chamado."""

    def __init__(self, segmentos: Sequence[FakeWhisperSegment] = ()) -> None:
        self._segmentos = segmentos
        self.chamadas: list[dict[str, Any]] = []

    def transcribe(self, audio: Any, **opcoes: Any) -> tuple[Iterable[FakeWhisperSegment], None]:
        self.chamadas.append(opcoes)
        return iter(self._segmentos), None
