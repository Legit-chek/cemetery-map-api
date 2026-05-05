class ApiClientError(Exception):
    def __init__(self, message: str, status_code: int = 500, code: str = "api_error", details: dict | None = None):
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details or {}
        super().__init__(message)
