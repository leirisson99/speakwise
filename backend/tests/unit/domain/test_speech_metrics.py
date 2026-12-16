import dataclasses

import pytest

from speakwise.domain.errors import InvalidValue
from speakwise.domain.value_objects.speech_metrics import (
    FaixaRitmo,
    Pausa,
    SpeechMetrics,
    VicioContado,
)


def test_total_de_vicios_soma_as_quantidades() -> None:
    metricas = SpeechMetrics(
        ritmo_ppm=150,
        faixa_ritmo=FaixaRitmo.DENTRO,
        vicios=(VicioContado("né", 3), VicioContado("tipo", 2)),
    )

    assert metricas.total_vicios == 5


def test_sem_vicios_o_total_e_zero() -> None:
    assert SpeechMetrics(ritmo_ppm=0, faixa_ritmo=None).total_vicios == 0


def test_rejeita_ritmo_negativo() -> None:
    with pytest.raises(InvalidValue):
        SpeechMetrics(ritmo_ppm=-1, faixa_ritmo=None)


def test_rejeita_pausa_com_fim_antes_do_inicio() -> None:
    with pytest.raises(InvalidValue):
        Pausa(inicio_s=3.0, fim_s=2.0)


def test_pausa_informa_a_duracao() -> None:
    assert Pausa(inicio_s=1.0, fim_s=2.5).duracao_s == 1.5


def test_rejeita_vicio_com_quantidade_menor_que_um() -> None:
    with pytest.raises(InvalidValue):
        VicioContado("né", 0)


def test_metricas_sao_imutaveis() -> None:
    metricas = SpeechMetrics(ritmo_ppm=150, faixa_ritmo=FaixaRitmo.DENTRO)

    with pytest.raises(dataclasses.FrozenInstanceError):
        metricas.ritmo_ppm = 10  # type: ignore[misc]
