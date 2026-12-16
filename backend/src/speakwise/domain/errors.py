class SpeakwiseError(Exception):
    """Base dos erros de domínio; a mensagem é para o usuário, em português."""


class InvalidValue(SpeakwiseError):
    """Valor que viola uma invariante de um value object."""


class EmptyReference(SpeakwiseError):
    """O texto de referência não tem nenhuma palavra."""


class NoSpeechDetected(SpeakwiseError):
    """O áudio não contém fala reconhecível."""


class InvalidAudio(SpeakwiseError):
    """O arquivo enviado não é um áudio legível."""


class PracticeTextNotFound(SpeakwiseError):
    """O texto de treino pedido não existe no catálogo."""


class TakeTooLong(SpeakwiseError):
    """O take passa da duração máxima permitida."""


class SessionNotFound(SpeakwiseError):
    """A sessão pedida não existe."""


class InvalidBodySamples(SpeakwiseError):
    """As amostras corporais enviadas estão malformadas ou fora dos limites."""


class AudioTooLarge(SpeakwiseError):
    """O áudio enviado passa do tamanho máximo permitido."""
