from pathlib import Path

import pytest

from speakwise.domain.errors import InvalidAudio
from speakwise.infrastructure.transcription.faster_whisper_transcriber import decodificar_audio
from tests.audio_fixtures import TAXA_HZ, escrever_wav_de_silencio


def test_decodifica_wav_gerado_por_codigo(tmp_path: Path) -> None:
    wav = escrever_wav_de_silencio(tmp_path / "silencio.wav", segundos=2.0)

    audio = decodificar_audio(wav)

    assert len(audio) == pytest.approx(2 * TAXA_HZ, abs=TAXA_HZ * 0.05)


@pytest.mark.parametrize("conteudo", [b"isto nao e audio", b""])
def test_arquivo_que_nao_e_audio_lanca_invalid_audio(tmp_path: Path, conteudo: bytes) -> None:
    arquivo = tmp_path / "falso.webm"
    arquivo.write_bytes(conteudo)

    with pytest.raises(InvalidAudio):
        decodificar_audio(arquivo)
