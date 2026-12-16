from datetime import UTC, datetime
from pathlib import Path

import pytest

from speakwise.domain.entities.practice_session import PracticeSession
from speakwise.domain.value_objects.reference_comparison import (
    Insercao,
    Omissao,
    ReferenceComparison,
    Troca,
)
from speakwise.domain.value_objects.speech_metrics import (
    FaixaRitmo,
    Pausa,
    SpeechMetrics,
    VicioContado,
)
from speakwise.domain.value_objects.word import Word
from speakwise.infrastructure.persistence.sqlite_session_repository import (
    SqliteSessionRepository,
)
from tests.builders import amostra, sessao


@pytest.fixture
def repositorio(tmp_path: Path) -> SqliteSessionRepository:
    return SqliteSessionRepository(tmp_path / "dados" / "speakwise.db")


def sessao_completa() -> PracticeSession:
    return sessao(
        id="completa",
        criada_em=datetime(2026, 12, 15, 9, 30, 15, 123456, tzinfo=UTC),
        texto_id="cafe",
        duracao_s=42.5,
        metricas_fala=SpeechMetrics(
            ritmo_ppm=151.5,
            faixa_ritmo=FaixaRitmo.DENTRO,
            vicios=(VicioContado("né", 3), VicioContado("tipo", 1)),
            pausas_longas=(Pausa(1.0, 2.2),),
            palavras_pouco_claras=(Word("talvez", 3.0, 3.4, 0.31),),
        ),
        comparacao=ReferenceComparison(
            wer=0.25,
            clareza=0.75,
            trocas=(Troca(1, "gosto", "gosta"),),
            omissoes=(Omissao(3, "quente"),),
            insercoes=(Insercao(2, "muito"),),
        ),
        amostras_corporais=(amostra(0), amostra(1, contato_visual=0.2)),
        caminho_audio="data/audio/abc.webm",
    )


def test_ida_e_volta_com_comparacao_e_corpo(repositorio: SqliteSessionRepository) -> None:
    original = sessao_completa()
    repositorio.salvar(original)

    assert repositorio.buscar("completa") == original


def test_ida_e_volta_sem_comparacao_nem_corpo(repositorio: SqliteSessionRepository) -> None:
    original = sessao(
        id="simples",
        metricas_fala=SpeechMetrics(ritmo_ppm=0.0, faixa_ritmo=None),
    )
    repositorio.salvar(original)

    assert repositorio.buscar("simples") == original


def test_buscar_inexistente_devolve_none(repositorio: SqliteSessionRepository) -> None:
    assert repositorio.buscar("nao-existe") is None


def test_cria_a_pasta_e_a_tabela_ao_construir(tmp_path: Path) -> None:
    caminho = tmp_path / "ainda" / "nao" / "existe" / "speakwise.db"

    SqliteSessionRepository(caminho)

    assert caminho.exists()


def test_reconstruir_o_repositorio_mantem_as_sessoes(tmp_path: Path) -> None:
    caminho = tmp_path / "speakwise.db"
    SqliteSessionRepository(caminho).salvar(sessao(id="persistida"))

    assert SqliteSessionRepository(caminho).buscar("persistida") is not None


def test_salvar_o_mesmo_id_substitui_a_sessao(repositorio: SqliteSessionRepository) -> None:
    repositorio.salvar(sessao(id="x", duracao_s=1.0))
    repositorio.salvar(sessao(id="x", duracao_s=2.0))

    resultado = repositorio.buscar("x")
    assert resultado is not None
    assert resultado.duracao_s == 2.0
