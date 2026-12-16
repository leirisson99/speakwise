import threading
from dataclasses import dataclass

from fastapi import Request

from speakwise.application.ports.transcriber import Transcriber
from speakwise.application.use_cases.analyze_take import (
    AnalyzeTake,
    AnalyzeTakePorts,
    AnalyzeTakeRules,
)
from speakwise.application.use_cases.get_session import GetSession
from speakwise.application.use_cases.list_practice_texts import ListPracticeTexts
from speakwise.domain.services.reference_comparator import ReferenceComparator
from speakwise.domain.services.speech_analyzer import SpeechAnalyzer
from speakwise.domain.value_objects.speech_config import SpeechConfig
from speakwise.domain.value_objects.take_limits import TakeLimits
from speakwise.infrastructure.catalog.json_text_catalog import JsonTextCatalog
from speakwise.infrastructure.clock import SystemClock
from speakwise.infrastructure.config import Settings
from speakwise.infrastructure.ids import UuidIdGenerator
from speakwise.infrastructure.persistence.sqlite_session_repository import (
    SqliteSessionRepository,
)
from speakwise.infrastructure.storage.local_audio_storage import LocalAudioStorage
from speakwise.infrastructure.transcription.faster_whisper_transcriber import (
    build_whisper_transcriber,
)

_TRAVA = threading.Lock()


@dataclass(frozen=True)
class Container:
    analyze_take: AnalyzeTake
    get_session: GetSession
    list_practice_texts: ListPracticeTexts
    max_audio_bytes: int


def build_container(settings: Settings, transcriber: Transcriber | None = None) -> Container:
    """Raiz de composição: a única função que conhece as implementações concretas.

    `transcriber` existe para os testes de ponta a ponta trocarem só o Whisper.
    """
    speech_config = SpeechConfig()
    sessoes = SqliteSessionRepository(settings.sqlite_path)
    textos = JsonTextCatalog(settings.texts_file)
    portas = AnalyzeTakePorts(
        transcriber=transcriber or build_whisper_transcriber(settings, speech_config),
        audio_storage=LocalAudioStorage(settings.audio_storage_dir),
        sessions=sessoes,
        texts=textos,
        clock=SystemClock(),
        ids=UuidIdGenerator(),
    )
    regras = AnalyzeTakeRules(
        speech_analyzer=SpeechAnalyzer(speech_config),
        reference_comparator=ReferenceComparator(),
        limits=TakeLimits(max_duracao_s=settings.max_take_seconds),
    )
    return Container(
        analyze_take=AnalyzeTake(portas, regras),
        get_session=GetSession(sessoes),
        list_practice_texts=ListPracticeTexts(textos),
        max_audio_bytes=settings.max_audio_mb * 1024 * 1024,
    )


def get_container(request: Request) -> Container:
    # Montado só na primeira requisição que precisa dele: importar o app e responder /health
    # não devem criar banco nem pastas.
    with _TRAVA:
        if request.app.state.container is None:
            request.app.state.container = build_container(request.app.state.settings)
        container: Container = request.app.state.container
    return container
