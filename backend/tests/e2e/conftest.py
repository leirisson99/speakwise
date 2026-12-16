from dataclasses import dataclass, field

import pytest
from fastapi.testclient import TestClient

from speakwise.api.app import create_app
from speakwise.api.dependencies import Container
from speakwise.application.ports.transcriber import Transcricao
from speakwise.application.use_cases.analyze_take import (
    AnalyzeTake,
    AnalyzeTakePorts,
    AnalyzeTakeRules,
)
from speakwise.application.use_cases.get_session import GetSession
from speakwise.application.use_cases.list_practice_texts import ListPracticeTexts
from speakwise.domain.entities.practice_text import PracticeText
from speakwise.domain.services.reference_comparator import ReferenceComparator
from speakwise.domain.services.speech_analyzer import SpeechAnalyzer
from speakwise.domain.value_objects.take_limits import TakeLimits
from speakwise.infrastructure.config import Settings
from tests.builders import palavras_em_sequencia
from tests.fakes import (
    FakeTranscriber,
    FixedClock,
    InMemoryAudioStorage,
    InMemorySessionRepository,
    InMemoryTextCatalog,
    SequentialIdGenerator,
)

TEXTO_CAFE = PracticeText("cafe", "Café", "Eu gosto de café.")


@dataclass
class Dobles:
    """Dublês por trás do contêiner; os testes ajustam o transcritor e inspecionam o resto."""

    transcritor: FakeTranscriber = field(
        default_factory=lambda: FakeTranscriber(
            Transcricao(tuple(palavras_em_sequencia(["eu", "gosto", "de", "café"])), 2.0)
        )
    )
    armazenamento: InMemoryAudioStorage = field(default_factory=InMemoryAudioStorage)
    sessoes: InMemorySessionRepository = field(default_factory=InMemorySessionRepository)
    catalogo: InMemoryTextCatalog = field(default_factory=lambda: InMemoryTextCatalog([TEXTO_CAFE]))

    def container(
        self, limites: TakeLimits | None = None, max_audio_bytes: int = 25 * 1024 * 1024
    ) -> Container:
        portas = AnalyzeTakePorts(
            transcriber=self.transcritor,
            audio_storage=self.armazenamento,
            sessions=self.sessoes,
            texts=self.catalogo,
            clock=FixedClock(),
            ids=SequentialIdGenerator(),
        )
        regras = AnalyzeTakeRules(SpeechAnalyzer(), ReferenceComparator(), limites or TakeLimits())
        return Container(
            analyze_take=AnalyzeTake(portas, regras),
            get_session=GetSession(self.sessoes),
            list_practice_texts=ListPracticeTexts(self.catalogo),
            max_audio_bytes=max_audio_bytes,
        )


@pytest.fixture
def settings() -> Settings:
    return Settings(_env_file=None, frontend_origin="http://localhost:3000")


@pytest.fixture
def client(settings: Settings) -> TestClient:
    return TestClient(create_app(settings))


@pytest.fixture
def dobles() -> Dobles:
    return Dobles()


@pytest.fixture
def client_com_dobles(settings: Settings, dobles: Dobles) -> TestClient:
    return TestClient(create_app(settings, dobles.container()))
