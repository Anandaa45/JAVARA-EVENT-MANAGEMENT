
class JavaraAIError(Exception):
    """Base exception for JAVARA AI Service."""


class ConfigurationError(JavaraAIError):
    """Raised when application configuration is invalid."""


class ProviderError(JavaraAIError):
    """Base exception for external AI providers."""


class GeminiError(ProviderError):
    """Base exception for Gemini API errors."""


class GeminiAuthenticationError(GeminiError):
    """Raised when Gemini authentication fails."""


class GeminiRateLimitError(GeminiError):
    """Raised when Gemini rate limits are exceeded."""


class GeminiTimeoutError(GeminiError):
    """Raised when a Gemini request times out."""


class GeminiResponseError(GeminiError):
    """Raised when Gemini returns an unusable response."""

class GeminiRequestError(GeminiError):
    """Raised when a Gemini request is invalid."""


class GeminiUnavailableError(GeminiError):
    """Raised when Gemini is temporarily unavailable."""


class GeminiConnectionError(GeminiError):
    """Raised when connection to Gemini fails."""