import json
from dataclasses import asdict
from datetime import datetime
from enum import Enum
from typing import Any

from speakwise.domain.entities.practice_session import PracticeSession
from speakwise.domain.value_objects.reference_comparison import (
    Insercao,
    Omissao,
    ReferenceComparison,
    Troca,
)
from speakwise.domain.value_objects.second_sample import SecondSample
from speakwise.domain.value_objects.speech_metrics import (
    FaixaRitmo,
    Pausa,
    SpeechMetrics,
    VicioContado,
)
from speakwise.domain.value_objects.word import Word


def _json(dados: Any) -> str:
    def como_json(objeto: object) -> Any:
        if isinstance(objeto, Enum):
            return objeto.value
        raise TypeError(f"Tipo sem serialização: {type(objeto).__name__}")

    return json.dumps(dados, default=como_json)


class SessionRecordMapper:
    """Converte a sessão de e para uma linha da tabela; só ele conhece o formato gravado."""

    def para_linha(self, sessao: PracticeSession) -> dict[str, Any]:
        return {
            "id": sessao.id,
            "criada_em": sessao.criada_em.isoformat(),
            "texto_id": sessao.texto_id,
            "duracao_s": sessao.duracao_s,
            "caminho_audio": sessao.caminho_audio,
            "fala": _json(asdict(sessao.metricas_fala)),
            "comparacao": _json(asdict(sessao.comparacao)) if sessao.comparacao else None,
            "corpo": _json([asdict(amostra) for amostra in sessao.amostras_corporais]),
        }

    def da_linha(self, linha: dict[str, Any]) -> PracticeSession:
        comparacao = linha["comparacao"]
        return PracticeSession(
            id=linha["id"],
            criada_em=datetime.fromisoformat(linha["criada_em"]),
            texto_id=linha["texto_id"],
            duracao_s=linha["duracao_s"],
            metricas_fala=self._fala(json.loads(linha["fala"])),
            comparacao=self._comparacao(json.loads(comparacao)) if comparacao else None,
            amostras_corporais=tuple(SecondSample(**a) for a in json.loads(linha["corpo"])),
            caminho_audio=linha["caminho_audio"],
        )

    @staticmethod
    def _fala(dados: dict[str, Any]) -> SpeechMetrics:
        faixa = dados["faixa_ritmo"]
        return SpeechMetrics(
            ritmo_ppm=dados["ritmo_ppm"],
            faixa_ritmo=FaixaRitmo(faixa) if faixa else None,
            vicios=tuple(VicioContado(**v) for v in dados["vicios"]),
            pausas_longas=tuple(Pausa(**p) for p in dados["pausas_longas"]),
            palavras_pouco_claras=tuple(Word(**w) for w in dados["palavras_pouco_claras"]),
        )

    @staticmethod
    def _comparacao(dados: dict[str, Any]) -> ReferenceComparison:
        return ReferenceComparison(
            wer=dados["wer"],
            clareza=dados["clareza"],
            trocas=tuple(Troca(**t) for t in dados["trocas"]),
            omissoes=tuple(Omissao(**o) for o in dados["omissoes"]),
            insercoes=tuple(Insercao(**i) for i in dados["insercoes"]),
        )
