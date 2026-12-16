from dataclasses import dataclass
from typing import Annotated

from fastapi import File, Form, UploadFile

from speakwise.domain.errors import AudioTooLarge, InvalidAudio

EXTENSAO_POR_TIPO = {
    "audio/webm": ".webm",
    "audio/ogg": ".ogg",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
    "audio/mpeg": ".mp3",
    "audio/mp4": ".m4a",
}
EXTENSAO_PADRAO = ".bin"


@dataclass(frozen=True)
class EnvioDeTake:
    audio: UploadFile
    texto_id: str | None
    corpo: str | None


def receber_envio(
    audio: Annotated[UploadFile, File()],
    texto_id: Annotated[str | None, Form()] = None,
    corpo: Annotated[str | None, Form()] = None,
) -> EnvioDeTake:
    # Regra de privacidade do projeto: o backend só recebe áudio, nunca vídeo.
    if not (audio.content_type or "").lower().startswith("audio/"):
        raise InvalidAudio("Envie apenas áudio; o vídeo nunca sai do navegador.")
    return EnvioDeTake(audio=audio, texto_id=texto_id, corpo=corpo)


def extensao_do_tipo(content_type: str | None) -> str:
    """O PyAV identifica o formato pelo conteúdo; a extensão é só para organizar a pasta."""
    tipo = (content_type or "").split(";")[0].strip().lower()
    return EXTENSAO_POR_TIPO.get(tipo, EXTENSAO_PADRAO)


def ler_audio(audio: UploadFile, limite_bytes: int) -> bytes:
    """Lê no máximo `limite_bytes + 1` bytes: o suficiente para saber se passou do teto."""
    conteudo = audio.file.read(limite_bytes + 1)
    if len(conteudo) > limite_bytes:
        raise AudioTooLarge("O áudio enviado passa do tamanho máximo permitido.")
    return conteudo
