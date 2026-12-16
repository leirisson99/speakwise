from collections.abc import Sequence
from typing import Protocol

from speakwise.domain.entities.practice_text import PracticeText


class TextCatalog(Protocol):
    def listar(self) -> Sequence[PracticeText]: ...

    def buscar(self, id_texto: str) -> PracticeText | None: ...
