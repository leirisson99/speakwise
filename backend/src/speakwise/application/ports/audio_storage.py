from pathlib import Path
from typing import Protocol


class AudioStorage(Protocol):
    def salvar(self, conteudo: bytes, extensao: str) -> Path:
        """Grava o áudio com nome escolhido pelo sistema; `extensao` inclui o ponto (".webm")."""
        ...

    def remover(self, caminho: Path) -> None: ...
