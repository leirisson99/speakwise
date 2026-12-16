from dataclasses import dataclass


@dataclass(frozen=True)
class PracticeText:
    id: str
    titulo: str
    conteudo: str
