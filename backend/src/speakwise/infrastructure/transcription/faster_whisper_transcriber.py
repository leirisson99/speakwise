from pathlib import Path

import numpy as np
from faster_whisper import decode_audio
from numpy.typing import NDArray


def decodificar_audio(caminho: Path) -> NDArray[np.float32]:
    audio: NDArray[np.float32] = decode_audio(str(caminho))
    return audio
