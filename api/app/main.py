import logging
from uuid import uuid4

from fastapi.encoders import jsonable_encoder
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy import text
from app.core.config import settings
from app.core.errors import AppError, make_error_payload
from app.core.rate_limit import rate_limiter
from app.db.session import Base, engine
from app.db.session import SessionLocal
from app.api import applications, audit, auth, burial_places, burials, cemeteries, documents, map_burials, queries, quarters, reports, tasks, web, ws
from app.models import *  # noqa

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("cemetery-api")

app = FastAPI(title="Cemetery Information System API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    logger.info("Database schema is ready")

@app.middleware("http")
async def request_logging(request: Request, call_next):
    trace_id = uuid4().hex
    request.state.trace_id = trace_id
    client_ip = request.client.host if request.client else "unknown"
    logger.info("%s %s", request.method, request.url.path)
    if request.url.path.startswith("/auth/"):
        if not rate_limiter.allow(f"auth:{client_ip}:{request.url.path}", settings.auth_rate_limit_per_minute, 60):
            return JSONResponse(
                status_code=429,
                content=make_error_payload("rate_limited", "Слишком много запросов авторизации", trace_id),
                headers={"X-Trace-Id": trace_id},
            )
    elif request.url.path.startswith("/queries/"):
        if not rate_limiter.allow(f"query:{client_ip}", settings.query_rate_limit_per_minute, 60):
            return JSONResponse(
                status_code=429,
                content=make_error_payload("rate_limited", "Слишком много запросов к данным", trace_id),
                headers={"X-Trace-Id": trace_id},
            )
    try:
        response = await call_next(request)
        response.headers["X-Trace-Id"] = trace_id
        logger.info("%s %s -> %s", request.method, request.url.path, response.status_code)
        return response
    except Exception as exc:
        logger.exception("Unhandled API error: %s", exc)
        return JSONResponse(
            status_code=500,
            content=make_error_payload("internal_error", "Внутренняя ошибка сервера", trace_id),
            headers={"X-Trace-Id": trace_id},
        )


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    trace_id = getattr(request.state, "trace_id", uuid4().hex)
    return JSONResponse(
        status_code=exc.status_code,
        content=make_error_payload(exc.code, exc.message, trace_id, exc.details),
        headers={"X-Trace-Id": trace_id},
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    trace_id = getattr(request.state, "trace_id", uuid4().hex)
    return JSONResponse(
        status_code=422,
        content=make_error_payload(
            "validation_error",
            "Ошибка валидации запроса",
            trace_id,
            {"errors": jsonable_encoder(exc.errors())},
        ),
        headers={"X-Trace-Id": trace_id},
    )


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    trace_id = getattr(request.state, "trace_id", uuid4().hex)
    message = exc.detail if isinstance(exc.detail, str) else "Ошибка запроса"
    details = exc.detail if isinstance(exc.detail, dict) else {}
    code = {
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
    }.get(exc.status_code, "http_error")
    return JSONResponse(
        status_code=exc.status_code,
        content=make_error_payload(code, message, trace_id, details),
        headers={"X-Trace-Id": trace_id},
    )

@app.get("/health")
def health():
    db = SessionLocal()
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "ok"}
    finally:
        db.close()

app.include_router(auth.router)
app.include_router(cemeteries.router)
app.include_router(cemeteries.commands_router)
app.include_router(quarters.router)
app.include_router(quarters.commands_router)
app.include_router(burial_places.router)
app.include_router(burial_places.commands_router)
app.include_router(burials.router)
app.include_router(map_burials.router)
app.include_router(applications.router)
app.include_router(documents.router)
app.include_router(reports.router)
app.include_router(audit.router)
app.include_router(queries.router)
app.include_router(tasks.router)
app.include_router(web.router)
app.include_router(ws.router)
