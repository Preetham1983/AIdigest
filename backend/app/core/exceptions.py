class AppException(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class NotFoundError(AppException):
    def __init__(self, resource: str, id: str | int):
        super().__init__(f"{resource} with id {id} not found", status_code=404)


class ValidationError(AppException):
    def __init__(self, message: str):
        super().__init__(message, status_code=422)


class AuthenticationError(AppException):
    def __init__(self, message: str = "Invalid credentials"):
        super().__init__(message, status_code=401)


class OllamaUnavailableError(AppException):
    def __init__(self):
        super().__init__("Ollama service is unavailable", status_code=503)


class PipelineError(AppException):
    def __init__(self, stage: str, message: str):
        super().__init__(f"Pipeline failed at {stage}: {message}", status_code=500)
