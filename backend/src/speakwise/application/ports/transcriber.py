from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from speakwise.domain.errors import InvalidValue
from speakwise.domain.value_objects.word import Word


@dataclass(frozen=True)
class Transcricao:
    palavras: tuple[Word, ...]
    duracao_s: float

    def __post_init__(self) -> None:
        if self.duracao_s < 0:
            raise InvalidValue("A duração da transcrição não pode ser negativa.")


class Transcriber(Protocol):
    def transcrever(self, caminho_audio: Path) -> Transcricao: ...
