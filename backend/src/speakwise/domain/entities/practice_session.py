from dataclasses import dataclass
from datetime import datetime

from speakwise.domain.errors import InvalidValue
from speakwise.domain.value_objects.reference_comparison import ReferenceComparison
from speakwise.domain.value_objects.second_sample import SecondSample
from speakwise.domain.value_objects.speech_metrics import SpeechMetrics


@dataclass(frozen=True)
class PracticeSession:
    id: str
    criada_em: datetime
    texto_id: str | None
    duracao_s: float
    metricas_fala: SpeechMetrics
    comparacao: ReferenceComparison | None
    amostras_corporais: tuple[SecondSample, ...]
    caminho_audio: str

    def __post_init__(self) -> None:
        if self.duracao_s < 0:
            raise InvalidValue("A duração da sessão não pode ser negativa.")
        if self.criada_em.tzinfo is None:
            raise InvalidValue("A data da sessão deve ter fuso horário.")
