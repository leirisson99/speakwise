from dataclasses import dataclass

from speakwise.domain.value_objects.second_sample import SecondSample


@dataclass(frozen=True)
class AnalyzeTakeInput:
    audio: bytes
    extensao_audio: str
    texto_id: str | None = None
    amostras_corporais: tuple[SecondSample, ...] = ()
