import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, ClassVar

import pytest

from speakwise.application.ports.transcriber import Transcricao
from speakwise.domain.errors import InvalidAudio, NoSpeechDetected
from speakwise.domain.value_objects.speech_config import SpeechConfig
from speakwise.domain.value_objects.word import Word
from speakwise.infrastructure.config import Settings
from speakwise.infrastructure.transcription.faster_whisper_transcriber import (
    FasterWhisperTranscriber,
    build_whisper_transcriber,
    decodificar_audio,
    montar_prompt,
)
from tests.audio_fixtures import TAXA_HZ, escrever_wav_de_silencio
from tests.fakes import FakeSpeechModel, FakeWhisperSegment, FakeWhisperWord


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


def transcritor_com(
    segmentos: list[FakeWhisperSegment], vicios: frozenset[str] = frozenset()
) -> FasterWhisperTranscriber:
    return FasterWhisperTranscriber(lambda: FakeSpeechModel(segmentos), vicios)


def segmento(*palavras: FakeWhisperWord) -> FakeWhisperSegment:
    return FakeWhisperSegment(words=palavras)


def transcrever(
    transcritor: FasterWhisperTranscriber, tmp_path: Path, segundos: float = 2.0
) -> Transcricao:
    wav = escrever_wav_de_silencio(tmp_path / "audio.wav", segundos=segundos)
    return transcritor.transcrever(wav)


def test_traduz_palavras_com_tempo_e_confianca(tmp_path: Path) -> None:
    transcritor = transcritor_com(
        [
            segmento(
                FakeWhisperWord(" Olá", 0.0, 0.4, 0.95), FakeWhisperWord(" mundo", 0.5, 0.9, 0.8)
            )
        ]
    )

    resultado = transcrever(transcritor, tmp_path)

    assert resultado.palavras == (
        Word("Olá", 0.0, 0.4, 0.95),
        Word("mundo", 0.5, 0.9, 0.8),
    )


def test_remove_espaco_inicial_e_descarta_palavras_vazias(tmp_path: Path) -> None:
    transcritor = transcritor_com(
        [segmento(FakeWhisperWord(" ", 0.0, 0.1, 0.9), FakeWhisperWord(" bom ", 0.2, 0.5, 0.9))]
    )

    resultado = transcrever(transcritor, tmp_path)

    assert [p.texto for p in resultado.palavras] == ["bom"]


def test_limita_a_confianca_ao_intervalo_0_a_1(tmp_path: Path) -> None:
    transcritor = transcritor_com([segmento(FakeWhisperWord(" ok", 0.0, 0.2, 1.0000001))])

    resultado = transcrever(transcritor, tmp_path)

    assert resultado.palavras[0].confianca == 1.0


def test_segmento_sem_palavras_e_ignorado(tmp_path: Path) -> None:
    transcritor = transcritor_com(
        [FakeWhisperSegment(words=None), segmento(FakeWhisperWord(" oi", 0.0, 0.2, 0.9))]
    )

    resultado = transcrever(transcritor, tmp_path)

    assert [p.texto for p in resultado.palavras] == ["oi"]


def test_duracao_vem_do_audio_decodificado(tmp_path: Path) -> None:
    transcritor = transcritor_com([segmento(FakeWhisperWord(" oi", 0.0, 0.2, 0.9))])

    resultado = transcrever(transcritor, tmp_path, segundos=2.0)

    assert resultado.duracao_s == pytest.approx(2.0, abs=0.05)


def chamar_e_devolver_opcoes(tmp_path: Path, vicios: frozenset[str]) -> dict[str, Any]:
    modelo = FakeSpeechModel([segmento(FakeWhisperWord(" oi", 0.0, 0.2, 0.9))])
    FasterWhisperTranscriber(lambda: modelo, vicios).transcrever(
        escrever_wav_de_silencio(tmp_path / "audio.wav", segundos=1.0)
    )
    return modelo.chamadas[0]


def test_initial_prompt_contem_os_vicios_configurados(tmp_path: Path) -> None:
    opcoes = chamar_e_devolver_opcoes(tmp_path, frozenset({"né", "tipo"}))

    assert "né" in opcoes["initial_prompt"]
    assert "tipo" in opcoes["initial_prompt"]


def test_pede_portugues_e_timestamps_por_palavra(tmp_path: Path) -> None:
    opcoes = chamar_e_devolver_opcoes(tmp_path, frozenset())

    assert opcoes["language"] == "pt"
    assert opcoes["word_timestamps"] is True


def test_montar_prompt_e_deterministico() -> None:
    assert montar_prompt(frozenset({"tipo", "né", "hum"})) == montar_prompt(
        frozenset({"hum", "né", "tipo"})
    )


def test_montar_prompt_sem_vicios_nao_tem_lista() -> None:
    assert montar_prompt(frozenset()) == ""


@pytest.mark.parametrize(
    "segmentos",
    [[], [FakeWhisperSegment(words=None)], [segmento(FakeWhisperWord(" ", 0.0, 0.1, 0.9))]],
)
def test_resultado_sem_palavras_lanca_no_speech_detected(
    tmp_path: Path, segmentos: list[FakeWhisperSegment]
) -> None:
    with pytest.raises(NoSpeechDetected):
        transcrever(transcritor_com(segmentos), tmp_path)


class CarregadorContador:
    def __init__(self, atraso_s: float = 0.0) -> None:
        self.vezes = 0
        self._atraso_s = atraso_s

    def __call__(self) -> FakeSpeechModel:
        self.vezes += 1
        time.sleep(self._atraso_s)
        return FakeSpeechModel([segmento(FakeWhisperWord(" oi", 0.0, 0.2, 0.9))])


def test_construir_o_transcritor_nao_carrega_o_modelo() -> None:
    carregador = CarregadorContador()

    FasterWhisperTranscriber(carregador, frozenset())

    assert carregador.vezes == 0


def test_carrega_o_modelo_uma_unica_vez_em_chamadas_seguidas(tmp_path: Path) -> None:
    carregador = CarregadorContador()
    transcritor = FasterWhisperTranscriber(carregador, frozenset())
    wav = escrever_wav_de_silencio(tmp_path / "audio.wav", segundos=1.0)

    transcritor.transcrever(wav)
    transcritor.transcrever(wav)

    assert carregador.vezes == 1


def test_carrega_o_modelo_uma_unica_vez_com_chamadas_simultaneas(tmp_path: Path) -> None:
    carregador = CarregadorContador(atraso_s=0.1)
    transcritor = FasterWhisperTranscriber(carregador, frozenset())
    wav = escrever_wav_de_silencio(tmp_path / "audio.wav", segundos=1.0)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda _: transcritor.transcrever(wav), range(4)))

    assert carregador.vezes == 1


class FakeWhisperModelClass:
    instancias: ClassVar[list[dict[str, Any]]] = []

    def __init__(self, tamanho: str, **opcoes: Any) -> None:
        self.instancias.append({"tamanho": tamanho, **opcoes})

    def transcribe(self, audio: Any, **opcoes: Any) -> tuple[list[FakeWhisperSegment], None]:
        return [segmento(FakeWhisperWord(" oi", 0.0, 0.2, 0.9))], None


def test_build_usa_modelo_e_compute_type_das_settings(tmp_path: Path) -> None:
    FakeWhisperModelClass.instancias.clear()
    settings = Settings(_env_file=None, whisper_model="tiny", whisper_compute_type="int8")

    transcritor = build_whisper_transcriber(settings, SpeechConfig(), FakeWhisperModelClass)
    assert FakeWhisperModelClass.instancias == []

    transcrever(transcritor, tmp_path)

    assert FakeWhisperModelClass.instancias == [
        {"tamanho": "tiny", "device": "cpu", "compute_type": "int8"}
    ]


def test_build_passa_os_vicios_da_config_ao_prompt(tmp_path: Path) -> None:
    modelo = FakeSpeechModel([segmento(FakeWhisperWord(" oi", 0.0, 0.2, 0.9))])

    class ClasseQueDevolveOModelo:
        def __new__(cls, *_: Any, **__: Any) -> FakeSpeechModel:  # type: ignore[misc]
            return modelo

    transcritor = build_whisper_transcriber(
        Settings(_env_file=None), SpeechConfig(vicios=frozenset({"pois"})), ClasseQueDevolveOModelo
    )
    transcrever(transcritor, tmp_path)

    assert "pois" in modelo.chamadas[0]["initial_prompt"]
