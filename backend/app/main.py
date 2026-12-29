from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from openai import APIError as OpenAIAPIError, APIStatusError as OpenAIAPIStatusError

from app.api.routes import admin, auth, cases, categories, drafts, evidence, intake, tasks, timeline
from app.core.config import settings
from app.core.logging import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=(
        "LegalCase AI backend — complaint drafting, evidence organization, and "
        "procedural guidance assistant for citizens. Not a substitute for a licensed lawyer."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(OpenAIAPIError)
async def openai_error_handler(request: Request, exc: OpenAIAPIError):
    # Covers connection failures, timeouts, auth errors (bad/missing GROQ_API_KEY),
    # deprecated/missing models (404), rate limits (429), and any Groq API error
    # not already handled inside the agent layer. Without this, these surface as
    # a bare-text 500 instead of a JSON body the frontend can show to the user.
    logger.error("Unhandled OpenAI/Groq API error on %s: %s", request.url.path, exc)
    detail = "The AI provider is temporarily unavailable. Try again shortly."
    if isinstance(exc, OpenAIAPIStatusError):
        if exc.status_code == 401:
            detail = "The AI provider rejected the API key. Check GROQ_API_KEY configuration."
        elif exc.status_code == 404:
            detail = "The configured AI model is unavailable or deprecated. Check GROQ_MODEL configuration."
        elif exc.status_code == 429:
            detail = "The AI provider is rate-limiting requests right now. Try again in a moment."
    return JSONResponse(status_code=502, content={"detail": detail})


@app.exception_handler(RuntimeError)
async def runtime_error_handler(request: Request, exc: RuntimeError):
    # Specifically catches the "GROQ_API_KEY is not set" case raised in provider.py
    # at first use, so a missing key gives a clear message instead of a stack trace.
    logger.error("Unhandled RuntimeError on %s: %s", request.url.path, exc)
    return JSONResponse(status_code=502, content={"detail": str(exc)})


app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(cases.router, prefix=settings.API_V1_PREFIX)
app.include_router(categories.router, prefix=settings.API_V1_PREFIX)
app.include_router(intake.router, prefix=settings.API_V1_PREFIX)
app.include_router(evidence.router, prefix=settings.API_V1_PREFIX)
app.include_router(drafts.router, prefix=settings.API_V1_PREFIX)
app.include_router(tasks.router, prefix=settings.API_V1_PREFIX)
app.include_router(timeline.router, prefix=settings.API_V1_PREFIX)
app.include_router(admin.router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "service": settings.PROJECT_NAME}
