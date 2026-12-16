from typing import Annotated

from fastapi import APIRouter, Depends

from speakwise.api.audio_upload import EnvioDeTake, extensao_do_tipo, receber_envio
from speakwise.api.dependencies import Container, get_container
from speakwise.api.schemas.sessions import SessionResponse, interpretar_corpo, para_resposta
from speakwise.application.dto.analyze_take import AnalyzeTakeInput

router = APIRouter()


@router.post("/sessions", status_code=201)
def criar_sessao(
    container: Annotated[Container, Depends(get_container)],
    envio: Annotated[EnvioDeTake, Depends(receber_envio)],
) -> SessionResponse:
    # Função síncrona de propósito: o FastAPI a executa numa thread, e a transcrição
    # (CPU) não trava o servidor.
    entrada = AnalyzeTakeInput(
        audio=envio.audio.file.read(),
        extensao_audio=extensao_do_tipo(envio.audio.content_type),
        texto_id=envio.texto_id,
        amostras_corporais=interpretar_corpo(envio.corpo),
    )
    return para_resposta(container.analyze_take.executar(entrada))
