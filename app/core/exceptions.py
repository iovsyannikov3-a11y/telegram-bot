"""Domain and application exception hierarchy.

Handlers and API routers translate these into user-facing messages and HTTP
responses; see docs/ARCHITECTURE.md section 23.
"""


class AppError(Exception):
    """Base class for all expected application errors."""

    message = "Внутренняя ошибка приложения."
    code = "app_error"

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.message)
        if message:
            self.message = message


class DomainError(AppError):
    code = "domain_error"


class ValidationError(DomainError):
    message = "Некорректные данные."
    code = "validation_error"


class NotFoundError(DomainError):
    message = "Объект не найден."
    code = "not_found"


class AccessDeniedError(DomainError):
    message = "Функция недоступна на текущем тарифе."
    code = "access_denied"


class LimitExceededError(DomainError):
    message = "Лимит использования исчерпан."
    code = "limit_exceeded"


class ExternalServiceError(AppError):
    code = "external_service_error"


class AIProviderError(ExternalServiceError):
    message = "AI-сервис временно недоступен."
    code = "ai_provider_error"


class PaymentProviderError(ExternalServiceError):
    message = "Платёжный сервис временно недоступен."
    code = "payment_provider_error"
