from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile

from speakwise.api.audio_upload import extensao_do_tipo
from speakwise.api.dependencies import Container, get_container
from speakwise.api.schemas.sessions import SessionResponse, para_resposta
from speakwise.application.dto.analyze_take import AnalyzeTakeInput

router = APIRouter()


@router.post("/sessions", status_code=201)
def criar_sessao(
    container: Annotated[Container, Depends(get_container)],
    audio: Annotated[UploadFile, File()],
    texto_id: Annotated[str | None, Form()] = None,
) -> SessionResponse:
    # Função síncrona de propósito: o FastAPI a executa numa thread, e a transcrição
    # (CPU) não trava o servidor.
    entrada = AnalyzeTakeInput(
        audio=audio.file.read(),
        extensao_audio=extensao_do_tipo(audio.content_type),
        texto_id=texto_id,
    )
    return para_resposta(container.analyze_take.executar(entrada))
