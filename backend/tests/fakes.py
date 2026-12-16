from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from speakwise.application.ports.transcriber import Transcricao
from speakwise.domain.entities.practice_session import PracticeSession
from speakwise.domain.entities.practice_text import PracticeText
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


class InMemorySessionRepository:
    def __init__(self) -> None:
        self.sessoes: dict[str, PracticeSession] = {}

    def salvar(self, sessao: PracticeSession) -> None:
        self.sessoes[sessao.id] = sessao

    def buscar(self, id_sessao: str) -> PracticeSession | None:
        return self.sessoes.get(id_sessao)


class InMemoryAudioStorage:
    def __init__(self) -> None:
        self.arquivos: dict[Path, bytes] = {}
        self.removidos: list[Path] = []

    def salvar(self, conteudo: bytes, extensao: str) -> Path:
        caminho = Path(f"audio-{len(self.arquivos) + len(self.removidos) + 1}{extensao}")
        self.arquivos[caminho] = conteudo
        return caminho

    def remover(self, caminho: Path) -> None:
        self.arquivos.pop(caminho, None)
        self.removidos.append(caminho)


class InMemoryTextCatalog:
    def __init__(self, textos: Sequence[PracticeText] = ()) -> None:
        self._textos = list(textos)

    def listar(self) -> Sequence[PracticeText]:
        return tuple(self._textos)

    def buscar(self, id_texto: str) -> PracticeText | None:
        return next((t for t in self._textos if t.id == id_texto), None)


class FixedClock:
    def __init__(self, instante: datetime | None = None) -> None:
        self._instante = instante or datetime(2026, 12, 15, 12, 0, tzinfo=UTC)

    def agora(self) -> datetime:
        return self._instante


class SequentialIdGenerator:
    def __init__(self) -> None:
        self._proximo = 0

    def novo_id(self) -> str:
        self._proximo += 1
        return f"sessao-{self._proximo}"
