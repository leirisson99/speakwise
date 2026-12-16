from typing import Annotated

from fastapi import APIRouter, Depends

from speakwise.api.dependencies import Container, get_container
from speakwise.api.schemas.texts import PracticeTextResponse

router = APIRouter()


@router.get("/textos")
def listar_textos(
    container: Annotated[Container, Depends(get_container)],
) -> list[PracticeTextResponse]:
    textos = container.list_practice_texts.executar()
    return [PracticeTextResponse(id=t.id, titulo=t.titulo, conteudo=t.conteudo) for t in textos]
