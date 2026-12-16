from collections.abc import Sequence
from dataclasses import dataclass, field

import jiwer

from speakwise.domain.errors import EmptyReference
from speakwise.domain.services.normalization import normalizar_texto
from speakwise.domain.value_objects.reference_comparison import (
    Insercao,
    Omissao,
    ReferenceComparison,
    Troca,
)
from speakwise.domain.value_objects.word import Word


@dataclass
class _Diferencas:
    trocas: list[Troca] = field(default_factory=list)
    omissoes: list[Omissao] = field(default_factory=list)
    insercoes: list[Insercao] = field(default_factory=list)


class ReferenceComparator:
    def comparar(self, referencia: str, palavras: Sequence[Word]) -> ReferenceComparison:
        referencia_normalizada = normalizar_texto(referencia)
        if not referencia_normalizada:
            raise EmptyReference("O texto de referência não tem palavras.")
        falado = " ".join(normalizar_texto(palavra.texto) for palavra in palavras).strip()

        resultado = jiwer.process_words(referencia_normalizada, falado)
        diferencas = self._diferencas(resultado)

        return ReferenceComparison(
            wer=resultado.wer,
            clareza=max(0.0, 1 - resultado.wer),
            trocas=tuple(diferencas.trocas),
            omissoes=tuple(diferencas.omissoes),
            insercoes=tuple(diferencas.insercoes),
        )

    @staticmethod
    def _diferencas(resultado: jiwer.WordOutput) -> _Diferencas:
        esperadas = resultado.references[0]
        faladas = resultado.hypotheses[0]
        diferencas = _Diferencas()
        for bloco in resultado.alignments[0]:
            if bloco.type == "substitute":
                for passo in range(bloco.ref_end_idx - bloco.ref_start_idx):
                    posicao = bloco.ref_start_idx + passo
                    falada = faladas[bloco.hyp_start_idx + passo]
                    diferencas.trocas.append(Troca(posicao, esperadas[posicao], falada))
            elif bloco.type == "delete":
                for posicao in range(bloco.ref_start_idx, bloco.ref_end_idx):
                    diferencas.omissoes.append(Omissao(posicao, esperadas[posicao]))
            elif bloco.type == "insert":
                for indice in range(bloco.hyp_start_idx, bloco.hyp_end_idx):
                    diferencas.insercoes.append(Insercao(bloco.ref_start_idx, faladas[indice]))
        return diferencas
