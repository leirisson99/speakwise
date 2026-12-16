from datetime import datetime

from pydantic import BaseModel, Field, TypeAdapter, ValidationError

from speakwise.domain.entities.practice_session import PracticeSession
from speakwise.domain.errors import InvalidBodySamples
from speakwise.domain.value_objects.second_sample import SecondSample


class VicioResponse(BaseModel):
    termo: str
    quantidade: int


class PausaResponse(BaseModel):
    inicio_s: float
    fim_s: float


class PalavraResponse(BaseModel):
    texto: str
    inicio_s: float
    fim_s: float
    confianca: float


class TrocaResponse(BaseModel):
    posicao: int
    esperada: str
    falada: str


class OmissaoResponse(BaseModel):
    posicao: int
    esperada: str


class InsercaoResponse(BaseModel):
    posicao: int
    falada: str


class AmostraResponse(BaseModel):
    segundo: int
    contato_visual: float
    cabeca_baixa: float
    maos_visiveis: float
    gestos: float
    postura: float
    sorriso: float


class SessionResponse(BaseModel):
    id: str
    criada_em: datetime
    texto_id: str | None
    duracao_s: float
    ritmo_ppm: float
    faixa_ritmo: str | None
    vicios: list[VicioResponse]
    total_vicios: int
    pausas_longas: list[PausaResponse]
    palavras_pouco_claras: list[PalavraResponse]
    clareza: float | None
    wer: float | None
    trocas: list[TrocaResponse] | None
    omissoes: list[OmissaoResponse] | None
    insercoes: list[InsercaoResponse] | None
    amostras_corporais: list[AmostraResponse]


def para_resposta(sessao: PracticeSession) -> SessionResponse:
    fala = sessao.metricas_fala
    comparacao = sessao.comparacao
    return SessionResponse(
        id=sessao.id,
        criada_em=sessao.criada_em,
        texto_id=sessao.texto_id,
        duracao_s=sessao.duracao_s,
        ritmo_ppm=fala.ritmo_ppm,
        faixa_ritmo=fala.faixa_ritmo.value if fala.faixa_ritmo else None,
        vicios=[VicioResponse(termo=v.termo, quantidade=v.quantidade) for v in fala.vicios],
        total_vicios=fala.total_vicios,
        pausas_longas=[
            PausaResponse(inicio_s=p.inicio_s, fim_s=p.fim_s) for p in fala.pausas_longas
        ],
        palavras_pouco_claras=[
            PalavraResponse(
                texto=w.texto, inicio_s=w.inicio_s, fim_s=w.fim_s, confianca=w.confianca
            )
            for w in fala.palavras_pouco_claras
        ],
        clareza=comparacao.clareza if comparacao else None,
        wer=comparacao.wer if comparacao else None,
        trocas=(
            [
                TrocaResponse(posicao=t.posicao, esperada=t.esperada, falada=t.falada)
                for t in comparacao.trocas
            ]
            if comparacao
            else None
        ),
        omissoes=(
            [OmissaoResponse(posicao=o.posicao, esperada=o.esperada) for o in comparacao.omissoes]
            if comparacao
            else None
        ),
        insercoes=(
            [InsercaoResponse(posicao=i.posicao, falada=i.falada) for i in comparacao.insercoes]
            if comparacao
            else None
        ),
        amostras_corporais=[
            AmostraResponse(
                segundo=a.segundo,
                contato_visual=a.contato_visual,
                cabeca_baixa=a.cabeca_baixa,
                maos_visiveis=a.maos_visiveis,
                gestos=a.gestos,
                postura=a.postura,
                sorriso=a.sorriso,
            )
            for a in sessao.amostras_corporais
        ],
    )


class SecondSampleIn(BaseModel):
    """Entrada do campo `corpo`; campos desconhecidos (como `semRosto`) são ignorados."""

    segundo: int = Field(ge=0)
    contato_visual: float = Field(ge=0, le=1)
    cabeca_baixa: float = Field(ge=0, le=1)
    maos_visiveis: float = Field(ge=0, le=1)
    gestos: float = Field(ge=0, le=1)
    postura: float = Field(ge=0, le=1)
    sorriso: float = Field(ge=0, le=1)


_AMOSTRAS = TypeAdapter(list[SecondSampleIn])


def interpretar_corpo(corpo: str | None) -> tuple[SecondSample, ...]:
    if not corpo:
        return ()
    try:
        amostras = _AMOSTRAS.validate_json(corpo)
    except ValidationError as erro:
        raise InvalidBodySamples("As amostras corporais enviadas são inválidas.") from erro
    return tuple(SecondSample(**amostra.model_dump()) for amostra in amostras)
