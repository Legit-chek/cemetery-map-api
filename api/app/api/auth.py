from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.errors import AppError
from app.db.session import get_db
from app.models import RefreshToken, Role, User
from app.schemas.common import AuthResponse, LoginRequest, LogoutRequest, LogoutResponse, RefreshTokenRequest, UserCreate, UserOut
from app.core.security import create_access_token, create_refresh_token, get_current_user, get_refresh_token_payload, hash_password, require_role, verify_password
from app.services.audit import log_action

router = APIRouter(prefix="/auth", tags=["auth"])

ROLE_DESCRIPTIONS = {
    "admin": "полный доступ ко всем данным",
    "manager": "основной пользователь web/mobile/desktop-клиентов",
    "chief_manager": "зарезервированная роль для следующего этапа",
}


def _ensure_roles(db: Session, role_names: list[str]) -> list[Role]:
    roles = db.query(Role).filter(Role.name.in_(role_names)).all()
    found = {role.name for role in roles}
    for name in role_names:
        if name in found:
            continue
        role = Role(name=name, description=ROLE_DESCRIPTIONS.get(name, name))
        db.add(role)
        db.flush()
        roles.append(role)
    db.commit()
    return roles


def _persist_refresh_token(db: Session, user: User, refresh_token: str) -> RefreshToken:
    payload = get_refresh_token_payload(refresh_token)
    row = RefreshToken(
        user_id=user.id,
        token_id=payload["jti"],
        expires_at=datetime.fromtimestamp(payload["exp"], tz=timezone.utc),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def _build_auth_response(user: User, access_token: str, refresh_token: str) -> AuthResponse:
    return AuthResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.access_token_expire_minutes * 60,
        user=user,
    )


def _issue_token_pair(db: Session, user: User) -> AuthResponse:
    access_token = create_access_token(user.username)
    refresh_token = create_refresh_token(user.username)
    _persist_refresh_token(db, user, refresh_token)
    return _build_auth_response(user, access_token, refresh_token)


def _as_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _get_active_refresh_token(db: Session, refresh_token: str) -> tuple[User, RefreshToken]:
    payload = get_refresh_token_payload(refresh_token)
    username = payload.get("sub")
    token_id = payload.get("jti")
    if not username or not token_id:
        raise AppError(code="invalid_refresh_token", message="Refresh token некорректен", status_code=401)

    user = db.query(User).filter(User.username == username, User.is_active.is_(True)).first()
    if not user:
        raise AppError(code="user_not_found", message="Пользователь не найден", status_code=401)

    token_row = (
        db.query(RefreshToken)
        .filter(RefreshToken.token_id == token_id, RefreshToken.user_id == user.id)
        .first()
    )
    if not token_row or token_row.revoked_at is not None:
        raise AppError(code="invalid_refresh_token", message="Refresh token недействителен", status_code=401)

    expires_at = _as_utc(token_row.expires_at)
    if expires_at <= datetime.now(timezone.utc):
        raise AppError(code="invalid_refresh_token", message="Refresh token недействителен", status_code=401)
    return user, token_row


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise AppError(code="invalid_credentials", message="Неверный логин или пароль", status_code=401)
    if not user.is_active:
        raise AppError(code="user_inactive", message="Пользователь отключен", status_code=403)
    user.last_login = datetime.now(timezone.utc)
    db.commit()
    log_action(db, user.id, "login", "users", user.id, ip_address=request.client.host if request.client else None)
    return _issue_token_pair(db, user)


@router.post("/refresh", response_model=AuthResponse)
def refresh(payload: RefreshTokenRequest, request: Request, db: Session = Depends(get_db)):
    user, token_row = _get_active_refresh_token(db, payload.refresh_token)
    token_row.revoked_at = datetime.now(timezone.utc)
    db.commit()
    log_action(db, user.id, "refresh", "refresh_tokens", token_row.id, ip_address=request.client.host if request.client else None)
    return _issue_token_pair(db, user)


@router.post("/logout", response_model=LogoutResponse)
def logout(payload: LogoutRequest, request: Request, db: Session = Depends(get_db)):
    user, token_row = _get_active_refresh_token(db, payload.refresh_token)
    token_row.revoked_at = datetime.now(timezone.utc)
    db.commit()
    log_action(db, user.id, "logout", "refresh_tokens", token_row.id, ip_address=request.client.host if request.client else None)
    return LogoutResponse(message="Выход выполнен")

@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user

@router.post("/users", response_model=UserOut, dependencies=[Depends(require_role("admin"))])
def create_user(payload: UserCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    roles = _ensure_roles(db, payload.role_names)
    user = User(username=payload.username, full_name=payload.full_name, password_hash=hash_password(payload.password), roles=roles)
    db.add(user)
    db.commit(); db.refresh(user)
    log_action(db, current_user.id, "create_user", "users", user.id)
    return user
