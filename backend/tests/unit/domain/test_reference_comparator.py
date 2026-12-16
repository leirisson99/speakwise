import pytest

from speakwise.domain.errors import EmptyReference
from speakwise.domain.services.reference_comparator import ReferenceComparator
from speakwise.domain.value_objects.reference_comparison import Insercao, Omissao, Troca
from speakwise.domain.value_objects.word import Word
from tests.builders import palavras_em_sequencia


def falado(frase: str) -> list[Word]:
    return palavras_em_sequencia(frase.split())


@pytest.mark.parametrize("referencia", ["", "   ", "... ?!"])
def test_referencia_sem_palavras_lanca_erro(referencia: str) -> None:
    with pytest.raises(EmptyReference):
        ReferenceComparator().comparar(referencia, falado("qualquer coisa"))


def test_transcricao_identica_tem_wer_0_e_clareza_1() -> None:
    comparacao = ReferenceComparator().comparar("eu gosto de café", falado("eu gosto de café"))

    assert comparacao.wer == 0
    assert comparacao.clareza == 1
    assert comparacao.trocas == comparacao.omissoes == comparacao.insercoes == ()


REFERENCIA_DE_10 = "um dois tres quatro cinco seis sete oito nove dez"


def test_uma_palavra_trocada_em_10_da_wer_0_1() -> None:
    comparacao = ReferenceComparator().comparar(
        REFERENCIA_DE_10, falado("um dois tres quatro cinto seis sete oito nove dez")
    )

    assert comparacao.wer == pytest.approx(0.1)
    assert comparacao.clareza == pytest.approx(0.9)


def test_troca_informa_esperada_falada_e_posicao() -> None:
    comparacao = ReferenceComparator().comparar(
        REFERENCIA_DE_10, falado("um dois tres quatro cinto seis sete oito nove dez")
    )

    assert comparacao.trocas == (Troca(posicao=4, esperada="cinco", falada="cinto"),)


def test_palavra_faltando_vira_omissao_e_nao_troca() -> None:
    comparacao = ReferenceComparator().comparar(
        REFERENCIA_DE_10, falado("um dois tres quatro seis sete oito nove dez")
    )

    assert comparacao.omissoes == (Omissao(posicao=4, esperada="cinco"),)
    assert comparacao.trocas == ()
    assert comparacao.wer == pytest.approx(0.1)


def test_palavra_a_mais_vira_insercao() -> None:
    comparacao = ReferenceComparator().comparar(
        "eu gosto de café", falado("eu gosto muito de café")
    )

    assert comparacao.insercoes == (Insercao(posicao=2, falada="muito"),)
    assert comparacao.wer == pytest.approx(0.25)


def test_diferenca_so_de_maiusculas_e_pontuacao_nao_conta() -> None:
    comparacao = ReferenceComparator().comparar(
        "Eu gosto de café, né?", falado("eu gosto de café né")
    )

    assert comparacao.wer == 0


def test_acento_diferente_conta_como_troca() -> None:
    comparacao = ReferenceComparator().comparar("ele é bom", falado("ele e bom"))

    assert comparacao.trocas == (Troca(posicao=1, esperada="é", falada="e"),)


def test_palavra_que_vira_vazia_apos_normalizar_e_ignorada() -> None:
    palavras = palavras_em_sequencia(["eu", "...", "gosto"])

    comparacao = ReferenceComparator().comparar("eu gosto", palavras)

    assert comparacao.wer == 0


def test_palavra_com_hifen_conta_como_duas_nos_dois_lados() -> None:
    comparacao = ReferenceComparator().comparar("o guarda-chuva", falado("o guarda chuva"))

    assert comparacao.wer == 0


def test_muitas_insercoes_levam_a_wer_acima_de_1_e_clareza_0() -> None:
    comparacao = ReferenceComparator().comparar("oi", falado("oi tudo bem com voce hoje"))

    assert comparacao.wer == 5
    assert comparacao.clareza == 0


def test_sem_palavras_faladas_tudo_vira_omissao_com_wer_1() -> None:
    comparacao = ReferenceComparator().comparar("eu gosto", [])

    assert comparacao.wer == 1
    assert comparacao.clareza == 0
    assert comparacao.omissoes == (Omissao(0, "eu"), Omissao(1, "gosto"))
