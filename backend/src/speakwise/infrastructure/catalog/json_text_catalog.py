import json
from collections.abc import Sequence
from pathlib import Path

from speakwise.domain.entities.practice_text import PracticeText


class JsonTextCatalog:
    def __init__(self, arquivo: Path) -> None:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        self._textos = tuple(PracticeText(**texto) for texto in dados)

    def listar(self) -> Sequence[PracticeText]:
        return self._textos

    def buscar(self, id_texto: str) -> PracticeText | None:
        return next((texto for texto in self._textos if texto.id == id_texto), None)
