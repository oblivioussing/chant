class AgentError(RuntimeError):
    """A user-facing service error with a stable HTTP status code."""

    def __init__(self, message: str, *, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
