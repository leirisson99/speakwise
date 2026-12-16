from pathlib import Path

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
