import wave
from pathlib import Path

TAXA_HZ = 16_000


def escrever_wav_de_silencio(caminho: Path, segundos: float) -> Path:
    """WAV mono de 16 bits só com zeros, gerado por código (sem arquivo no repositório)."""
    with wave.open(str(caminho), "wb") as arquivo:
        arquivo.setnchannels(1)
        arquivo.setsampwidth(2)
        arquivo.setframerate(TAXA_HZ)
        arquivo.writeframes(b"\x00\x00" * int(TAXA_HZ * segundos))
    return caminho
