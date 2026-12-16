from speakwise.api.app import create_app
from speakwise.infrastructure.config import Settings

app = create_app(Settings())
