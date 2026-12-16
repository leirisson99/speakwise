from fastapi import Request
from fastapi.responses import JSONResponse

from speakwise.domain.errors import (
    AudioTooLarge,
    InvalidAudio,
    InvalidBodySamples,
    SessionNotFound,
    SpeakwiseError,
)

STATUS_PADRAO = 500

# Cada spec registra aqui os seus erros; a tradução para HTTP só existe na camada api.
STATUS_POR_ERRO: dict[type[SpeakwiseError], int] = {
    AudioTooLarge: 413,
    InvalidAudio: 415,
    InvalidBodySamples: 422,
    SessionNotFound: 404,
}


def _status_de(erro: SpeakwiseError) -> int:
    for tipo in type(erro).__mro__:
        if tipo in STATUS_POR_ERRO:
            return STATUS_POR_ERRO[tipo]
    return STATUS_PADRAO


async def tratar_erro_de_dominio(_: Request, erro: Exception) -> JSONResponse:
    # Registrado só para SpeakwiseError; o assert estreita o tipo que o Starlette exige.
    assert isinstance(erro, SpeakwiseError)
    return JSONResponse(status_code=_status_de(erro), content={"erro": str(erro)})
