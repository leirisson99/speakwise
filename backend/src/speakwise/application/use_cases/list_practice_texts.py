from collections.abc import Sequence

from speakwise.application.ports.text_catalog import TextCatalog
from speakwise.domain.entities.practice_text import PracticeText


class ListPracticeTexts:
    def __init__(self, texts: TextCatalog) -> None:
        self._texts = texts

    def executar(self) -> Sequence[PracticeText]:
        return tuple(self._texts.listar())
