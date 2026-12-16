EXTENSAO_POR_TIPO = {
    "audio/webm": ".webm",
    "audio/ogg": ".ogg",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
    "audio/mpeg": ".mp3",
    "audio/mp4": ".m4a",
}
EXTENSAO_PADRAO = ".bin"


def extensao_do_tipo(content_type: str | None) -> str:
    """O PyAV identifica o formato pelo conteúdo; a extensão é só para organizar a pasta."""
    tipo = (content_type or "").split(";")[0].strip().lower()
    return EXTENSAO_POR_TIPO.get(tipo, EXTENSAO_PADRAO)
