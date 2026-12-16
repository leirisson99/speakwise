import pytest

from speakwise.domain.services.speech_analyzer import SpeechAnalyzer
from speakwise.domain.value_objects.speech_config import SpeechConfig
from speakwise.domain.value_objects.speech_metrics import FaixaRitmo, Pausa, VicioContado
from tests.builders import palavra, palavras_em_sequencia, palavras_em_um_minuto


def test_120_palavras_em_60_segundos_dao_120_ppm() -> None:
    palavras = palavras_em_sequencia(["palavra"] * 120, duracao_cada_s=0.5)

    metricas = SpeechAnalyzer().analisar(palavras)

    assert metricas.ritmo_ppm == 120


def test_sem_palavras_devolve_metricas_zeradas() -> None:
    metricas = SpeechAnalyzer().analisar([])

    assert metricas.ritmo_ppm == 0
    assert metricas.faixa_ritmo is None
    assert metricas.total_vicios == 0
    assert metricas.pausas_longas == ()
    assert metricas.palavras_pouco_claras == ()


def test_duracao_zero_nao_divide_por_zero() -> None:
    metricas = SpeechAnalyzer().analisar([palavra(inicio=1.0, fim=1.0)])

    assert metricas.ritmo_ppm == 0
    assert metricas.faixa_ritmo is None


def test_ritmo_conta_do_inicio_da_primeira_ao_fim_da_ultima_palavra() -> None:
    palavras = [palavra(inicio=10.0, fim=10.5), palavra(inicio=11.5, fim=12.0)]

    metricas = SpeechAnalyzer().analisar(palavras)

    assert metricas.ritmo_ppm == pytest.approx(60)


@pytest.mark.parametrize(
    ("palavras_por_minuto", "faixa"),
    [
        (100, FaixaRitmo.ABAIXO),
        (129, FaixaRitmo.ABAIXO),
        (130, FaixaRitmo.DENTRO),
        (150, FaixaRitmo.DENTRO),
        (170, FaixaRitmo.DENTRO),
        (171, FaixaRitmo.ACIMA),
        (200, FaixaRitmo.ACIMA),
    ],
)
def test_classifica_o_ritmo_na_faixa_da_config(palavras_por_minuto: int, faixa: FaixaRitmo) -> None:
    metricas = SpeechAnalyzer().analisar(palavras_em_um_minuto(palavras_por_minuto))

    assert metricas.faixa_ritmo is faixa


def test_faixa_segue_a_config_informada() -> None:
    config = SpeechConfig(ritmo_minimo_ppm=50, ritmo_maximo_ppm=60)

    metricas = SpeechAnalyzer(config).analisar(palavras_em_um_minuto(55))

    assert metricas.faixa_ritmo is FaixaRitmo.DENTRO


def test_conta_ne_e_tipo_como_vicios_por_termo() -> None:
    palavras = palavras_em_sequencia(["eu", "né", "gosto", "tipo", "de", "né"])

    metricas = SpeechAnalyzer().analisar(palavras)

    assert metricas.vicios == (VicioContado("né", 2), VicioContado("tipo", 1))
    assert metricas.total_vicios == 3


def test_ne_com_maiuscula_e_pontuacao_conta_como_vicio() -> None:
    metricas = SpeechAnalyzer().analisar(palavras_em_sequencia(["Né?"]))

    assert metricas.vicios == (VicioContado("né", 1),)


def test_usa_so_os_vicios_da_config() -> None:
    config = SpeechConfig(vicios=frozenset({"pois"}))

    metricas = SpeechAnalyzer(config).analisar(palavras_em_sequencia(["né", "pois", "tipo"]))

    assert metricas.vicios == (VicioContado("pois", 1),)


def test_vicio_da_config_com_maiuscula_tambem_e_reconhecido() -> None:
    config = SpeechConfig(vicios=frozenset({"Pois"}))

    metricas = SpeechAnalyzer(config).analisar(palavras_em_sequencia(["pois"]))

    assert metricas.vicios == (VicioContado("pois", 1),)


def test_ordena_por_quantidade_e_depois_por_termo() -> None:
    palavras = palavras_em_sequencia(["tipo", "assim", "né", "né"])

    metricas = SpeechAnalyzer().analisar(palavras)

    assert [v.termo for v in metricas.vicios] == ["né", "assim", "tipo"]


def test_fala_sem_vicios_nao_lista_nenhum() -> None:
    metricas = SpeechAnalyzer().analisar(palavras_em_sequencia(["bom", "dia"]))

    assert metricas.vicios == ()


def test_pausa_de_0_8_segundos_e_longa() -> None:
    palavras = [palavra(inicio=0.0, fim=1.0), palavra(inicio=1.8, fim=2.3)]

    metricas = SpeechAnalyzer().analisar(palavras)

    assert metricas.pausas_longas == (Pausa(inicio_s=1.0, fim_s=1.8),)


def test_pausa_de_0_79_segundos_nao_e_longa() -> None:
    palavras = [palavra(inicio=0.0, fim=1.0), palavra(inicio=1.79, fim=2.3)]

    metricas = SpeechAnalyzer().analisar(palavras)

    assert metricas.pausas_longas == ()


def test_palavras_sobrepostas_nao_formam_pausa() -> None:
    palavras = [palavra(inicio=0.0, fim=1.0), palavra(inicio=0.9, fim=1.5)]

    assert SpeechAnalyzer().analisar(palavras).pausas_longas == ()


def test_pausa_longa_segue_o_limite_da_config() -> None:
    config = SpeechConfig(pausa_longa_s=0.3)
    palavras = [palavra(inicio=0.0, fim=1.0), palavra(inicio=1.3, fim=2.0)]

    metricas = SpeechAnalyzer(config).analisar(palavras)

    assert len(metricas.pausas_longas) == 1


def test_confianca_0_49_e_pouco_clara() -> None:
    metricas = SpeechAnalyzer().analisar([palavra("talvez", confianca=0.49)])

    assert [p.texto for p in metricas.palavras_pouco_claras] == ["talvez"]


def test_confianca_0_5_nao_e_pouco_clara() -> None:
    metricas = SpeechAnalyzer().analisar([palavra("talvez", confianca=0.5)])

    assert metricas.palavras_pouco_claras == ()


def test_pouco_clara_guarda_texto_tempo_e_confianca() -> None:
    duvidosa = palavra("talvez", inicio=3.0, fim=3.4, confianca=0.3)

    metricas = SpeechAnalyzer().analisar([palavra("sim"), duvidosa])

    assert metricas.palavras_pouco_claras == (duvidosa,)
