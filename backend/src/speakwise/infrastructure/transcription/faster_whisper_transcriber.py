from pathlib import Path

import numpy as np
from av.error import FFmpegError
from faster_whisper import decode_audio
from numpy.typing import NDArray

from speakwise.domain.errors import InvalidAudio


def decodificar_audio(caminho: Path) -> NDArray[np.float32]:
    try:
        audio: NDArray[np.float32] = decode_audio(str(caminho))
    except FFmpegError as erro:
        raise InvalidAudio("O arquivo enviado não é um áudio legível.") from erro
    return audio
