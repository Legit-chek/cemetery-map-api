from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AppError(Exception):
    code: str
    message: str
    status_code: int = 400
    details: dict | None = field(default=None)


def make_error_payload(code: str, message: str, trace_id: str, details: dict | None = None) -> dict:
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details or {},
            "trace_id": trace_id,
        }
    }
