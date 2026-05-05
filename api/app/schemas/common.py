from datetime import date, datetime
from decimal import Decimal
from typing import Any
from pydantic import BaseModel, ConfigDict

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RoleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class UserCreate(BaseModel):
    username: str
    password: str
    full_name: str
    role_names: list[str] = ["manager"]


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    full_name: str
    is_active: bool
    roles: list[RoleOut]


class LoginRequest(BaseModel):
    username: str
    password: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: str


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut


class LogoutResponse(BaseModel):
    message: str


class ErrorBody(BaseModel):
    code: str
    message: str
    details: dict = {}
    trace_id: str


class ErrorResponse(BaseModel):
    error: ErrorBody

class CemeteryBase(BaseModel):
    name: str
    status: str = "open"
    area: Decimal = Decimal("0")
    has_quarters: bool = True
    address: str | None = None
    notes: str | None = None

class CemeteryCreate(CemeteryBase): pass

class CemeteryOut(CemeteryBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int

class QuarterCreate(BaseModel):
    cemetery_id: int
    name: str
    status: str = "active"
    x: Decimal = Decimal("0")
    y: Decimal = Decimal("0")
    width: Decimal = Decimal("8")
    height: Decimal = Decimal("6")
    notes: str | None = None

class QuarterOut(QuarterCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int

class BurialPlaceCreate(BaseModel):
    cemetery_id: int
    quarter_id: int | None = None
    place_number: str
    place_type: str = "single"
    status: str = "free"
    width_m: Decimal = Decimal("2")
    height_m: Decimal = Decimal("1.5")
    area_sq_m: Decimal = Decimal("3")
    x: Decimal = Decimal("0")
    y: Decimal = Decimal("0")
    width: Decimal = Decimal("1")
    height: Decimal = Decimal("1")
    rotation: Decimal = Decimal("0")
    shape: str = "rectangle"
    notes: str | None = None

class BurialPlaceOut(BurialPlaceCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    version: int
    owner_id: int

class BurialCreate(BaseModel):
    cemetery_id: int
    quarter_id: int | None = None
    burial_place_id: int | None = None
    burial_number: str
    type: str
    status: str = "occupied"
    deceased_full_name: str
    deceased_birth_date: date | None = None
    deceased_death_date: date | None = None
    burial_date: date | None = None
    responsible_person_full_name: str | None = None
    responsible_person_phone: str | None = None
    funeral_company: str | None = None
    notes: str | None = None
class BurialOut(BurialCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int

class ApplicationCreate(BaseModel):
    kind: str = "new_burial"
    status: str = "draft"
    applicant_full_name: str
    applicant_phone: str | None = None
    applicant_address: str | None = None
    applicant_passport: str | None = None
    deceased_full_name: str
    deceased_birth_date: date | None = None
    deceased_death_date: date | None = None
    burial_date: date | None = None
    requested_cemetery_id: int | None = None
    requested_quarter_id: int | None = None
    requested_burial_place_id: int | None = None
    requested_burial_number: str | None = None
    responsible_person_full_name: str | None = None
    responsible_person_phone: str | None = None
    ritual_company: str | None = None
    notes: str | None = None
    source: str = "paper"

class ApplicationStatusUpdate(BaseModel):
    status: str

class ApplicationOut(ApplicationCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int
    registered_by_user_id: int

class DocumentCreate(BaseModel):
    burial_id: int
    document_type: str
    file_path: str

class DocumentOut(DocumentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int
    generated_at: datetime

class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int | None
    action: str
    table_name: str
    record_id: int | None
    old_value: str | None
    new_value: str | None
    ip_address: str | None
    created_at: datetime

class TaskOut(BaseModel):
    task_id: str
    status: str
    message: str | None = None


class TaskStatusOut(BaseModel):
    task_id: str
    name: str
    status: str
    owner_id: int
    attempts: int = 0
    result: dict[str, Any] | str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    archived_at: datetime | None = None


class TaskArchiveOut(BaseModel):
    archived_count: int
    older_than_days: int
