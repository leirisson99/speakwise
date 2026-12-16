from dataclasses import dataclass
from pathlib import Path

from speakwise.application.dto.analyze_take import AnalyzeTakeInput
from speakwise.application.ports.audio_storage import AudioStorage
from speakwise.application.ports.clock import Clock
from speakwise.application.ports.id_generator import IdGenerator
from speakwise.application.ports.session_repository import SessionRepository
from speakwise.application.ports.text_catalog import TextCatalog
from speakwise.application.ports.transcriber import Transcriber, Transcricao
from speakwise.domain.entities.practice_session import PracticeSession
from speakwise.domain.entities.practice_text import PracticeText
from speakwise.domain.errors import PracticeTextNotFound, SpeakwiseError, TakeTooLong
from speakwise.domain.services.reference_comparator import ReferenceComparator
from speakwise.domain.services.speech_analyzer import SpeechAnalyzer
from speakwise.domain.value_objects.take_limits import TakeLimits


@dataclass(frozen=True)
class AnalyzeTakePorts:
    transcriber: Transcriber
    audio_storage: AudioStorage
    sessions: SessionRepository
    texts: TextCatalog
    clock: Clock
    ids: IdGenerator


@dataclass(frozen=True)
class AnalyzeTakeRules:
    speech_analyzer: SpeechAnalyzer
    reference_comparator: ReferenceComparator
    limits: TakeLimits


class AnalyzeTake:
    def __init__(self, ports: AnalyzeTakePorts, rules: AnalyzeTakeRules) -> None:
        self._ports = ports
        self._rules = rules

    def executar(self, entrada: AnalyzeTakeInput) -> PracticeSession:
        texto = self._texto_de_referencia(entrada.texto_id)
        caminho = self._ports.audio_storage.salvar(entrada.audio, entrada.extensao_audio)
        transcricao = self._transcrever(caminho)
        comparacao = (
            self._rules.reference_comparator.comparar(texto.conteudo, transcricao.palavras)
            if texto
            else None
        )
        sessao = PracticeSession(
            id=self._ports.ids.novo_id(),
            criada_em=self._ports.clock.agora(),
            texto_id=entrada.texto_id,
            duracao_s=transcricao.duracao_s,
            metricas_fala=self._rules.speech_analyzer.analisar(transcricao.palavras),
            comparacao=comparacao,
            amostras_corporais=entrada.amostras_corporais,
            caminho_audio=str(caminho),
        )
        self._ports.sessions.salvar(sessao)
        return sessao

    def _texto_de_referencia(self, texto_id: str | None) -> PracticeText | None:
        if texto_id is None:
            return None
        texto = self._ports.texts.buscar(texto_id)
        if texto is None:
            raise PracticeTextNotFound("O texto de treino escolhido não existe.")
        return texto

    def _transcrever(self, caminho: Path) -> Transcricao:
        try:
            transcricao = self._ports.transcriber.transcrever(caminho)
            if transcricao.duracao_s > self._rules.limits.max_duracao_s:
                raise TakeTooLong("O take passa da duração máxima permitida.")
        except SpeakwiseError:
            self._ports.audio_storage.remover(caminho)
            raise
        return transcricao
