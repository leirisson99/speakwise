import re
from pathlib import Path
from uuid import uuid4

_EXTENSAO_VALIDA = re.compile(r"^\.[a-z0-9]{1,5}$")
_EXTENSAO_PADRAO = ".bin"


class LocalAudioStorage:
    def __init__(self, pasta: Path) -> None:
        self._pasta = pasta
        pasta.mkdir(parents=True, exist_ok=True)

    def salvar(self, conteudo: bytes, extensao: str) -> Path:
        # Nome e extensão nunca vêm do cliente como estão: impede sobrescrever arquivos
        # ou escapar da pasta com caminhos como "../../x".
        caminho = self._pasta / f"{uuid4().hex}{self._extensao_segura(extensao)}"
        caminho.write_bytes(conteudo)
        return caminho

    def remover(self, caminho: Path) -> None:
        if caminho.resolve().is_relative_to(self._pasta.resolve()):
            caminho.unlink(missing_ok=True)

    @staticmethod
    def _extensao_segura(extensao: str) -> str:
        minuscula = extensao.lower()
        return minuscula if _EXTENSAO_VALIDA.match(minuscula) else _EXTENSAO_PADRAO
