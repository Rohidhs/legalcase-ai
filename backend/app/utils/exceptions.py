from fastapi import HTTPException, status


class NotFoundError(HTTPException):
    def __init__(self, detail: str = "Resource not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class ConflictError(HTTPException):
    def __init__(self, detail: str = "Resource already exists"):
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)


class ForbiddenError(HTTPException):
    def __init__(self, detail: str = "You do not have access to this resource"):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class UpstreamAIError(HTTPException):
    """Raised when the LLM provider fails or returns something unusable. 502 signals
    'we're fine, the upstream AI provider isn't' — distinct from our own bugs (500)."""

    def __init__(self, detail: str = "The AI provider is temporarily unavailable. Try again shortly."):
        super().__init__(status_code=status.HTTP_502_BAD_GATEWAY, detail=detail)


class UnsupportedFileTypeError(HTTPException):
    def __init__(self, detail: str = "This file type isn't supported"):
        super().__init__(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail=detail)


class FileTooLargeError(HTTPException):
    def __init__(self, detail: str = "File is too large"):
        super().__init__(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=detail)
