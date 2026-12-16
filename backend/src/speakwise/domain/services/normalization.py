import re
import unicodedata

_PONTUACAO = re.compile(r"[^\w\s]|_")


def normalizar_texto(texto: str) -> str:
    """Minúsculas, pontuação vira espaço, espaços colapsados; acentos são mantidos."""
    composto = unicodedata.normalize("NFC", texto).lower()
    return " ".join(_PONTUACAO.sub(" ", composto).split())
