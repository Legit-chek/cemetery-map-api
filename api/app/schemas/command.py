from __future__ import annotations

from datetime import date

import re
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictCommandModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class CemeteryCommandBase(StrictCommandModel):
    name: str = Field(min_length=1, max_length=200)
    status: str = Field(default="open", min_length=1, max_length=50)
    area: Decimal = Field(default=Decimal("0"), ge=0)
    has_quarters: bool = True
    address: str | None = Field(default=None, max_length=1000)
    notes: str | None = None


class CemeteryCreateCommand(CemeteryCommandBase):
    pass


class CemeteryUpdateCommand(CemeteryCommandBase):
    pass


class QuarterCommandBase(StrictCommandModel):
    cemetery_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=100)
    status: str = Field(default="active", min_length=1, max_length=50)
    x: Decimal = Field(ge=0)
    y: Decimal = Field(ge=0)
    width: Decimal = Field(gt=0)
    height: Decimal = Field(gt=0)
    notes: str | None = None


class QuarterCreateCommand(QuarterCommandBase):
    pass


class QuarterUpdateCommand(QuarterCommandBase):
    pass


class BurialCommandBase(StrictCommandModel):
    cemetery_id: int = Field(gt=0)
    quarter_id: int | None = Field(default=None, gt=0)
    burial_place_id: int = Field(gt=0)
    burial_number: str = Field(min_length=1, max_length=100)
    type: str = Field(min_length=1, max_length=50)
    status: str = Field(default="occupied", min_length=1, max_length=50)
    deceased_full_name: str = Field(min_length=1, max_length=255)
    deceased_birth_date: date | None = None
    deceased_death_date: date | None = None
    burial_date: date | None = None
    responsible_person_full_name: str | None = Field(default=None, max_length=255)
    responsible_person_phone: str | None = Field(default=None, max_length=50)
    funeral_company: str | None = Field(default=None, max_length=255)
    notes: str | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "BurialCommandBase":
        if self.deceased_birth_date and self.deceased_death_date and self.deceased_birth_date > self.deceased_death_date:
            raise ValueError("Дата рождения не может быть позже даты смерти")
        if self.deceased_death_date and self.burial_date and self.deceased_death_date > self.burial_date:
            raise ValueError("Дата захоронения не может быть раньше даты смерти")
        return self


class BurialCreateCommand(BurialCommandBase):
    pass


class BurialUpdateCommand(BurialCommandBase):
    expected_version: int = Field(ge=1)


PLACE_NUMBER_PATTERN = re.compile(r"^[A-Za-zА-Яа-я0-9-]{1,100}$")


class BurialPlaceCommandBase(StrictCommandModel):
    cemetery_id: int = Field(gt=0)
    quarter_id: int | None = Field(default=None, gt=0)
    place_number: str = Field(min_length=1, max_length=100)
    place_type: str = Field(default="single", min_length=1, max_length=50)
    status: str = Field(default="free", min_length=1, max_length=50)
    width_m: Decimal = Field(gt=0)
    height_m: Decimal = Field(gt=0)
    x: Decimal = Field(ge=0)
    y: Decimal = Field(ge=0)
    width: Decimal = Field(gt=0)
    height: Decimal = Field(gt=0)
    rotation: Decimal = Field(default=Decimal("0"))
    shape: str = Field(default="rectangle", min_length=1, max_length=50)
    notes: str | None = None

    @field_validator("place_number")
    @classmethod
    def validate_place_number(cls, value: str) -> str:
        if not PLACE_NUMBER_PATTERN.fullmatch(value):
            raise ValueError("Номер места может содержать только буквы, цифры и дефис")
        return value

    @model_validator(mode="after")
    def validate_shape(self) -> "BurialPlaceCommandBase":
        if self.shape not in {"rectangle", "square"}:
            raise ValueError("Поддерживаются только формы rectangle и square")
        if self.shape == "square" and self.width != self.height:
            raise ValueError("Для формы square ширина и высота должны совпадать")
        if self.shape == "square" and self.width_m != self.height_m:
            raise ValueError("Для формы square ширина и длина в метрах должны совпадать")
        return self


class BurialPlaceCreateCommand(BurialPlaceCommandBase):
    pass


class BurialPlaceUpdateCommand(BurialPlaceCommandBase):
    expected_version: int = Field(ge=1)


class MapBurialCreateCommand(StrictCommandModel):
    existing_burial_place_id: int | None = Field(default=None, gt=0)
    cemetery_id: int = Field(gt=0)
    quarter_id: int | None = Field(default=None, gt=0)
    place_number: str | None = Field(default=None, min_length=1, max_length=100)
    place_type: str = Field(default="single", min_length=1, max_length=50)
    width_m: Decimal | None = Field(default=None, gt=0)
    height_m: Decimal | None = Field(default=None, gt=0)
    x: Decimal | None = Field(default=None, ge=0)
    y: Decimal | None = Field(default=None, ge=0)
    width: Decimal | None = Field(default=None, gt=0)
    height: Decimal | None = Field(default=None, gt=0)
    rotation: Decimal = Field(default=Decimal("0"))
    shape: str = Field(default="rectangle", min_length=1, max_length=50)
    deceased_full_name: str = Field(min_length=1, max_length=255)
    deceased_birth_date: date | None = None
    deceased_death_date: date | None = None
    burial_date: date | None = None
    responsible_person_full_name: str | None = Field(default=None, max_length=255)
    responsible_person_phone: str | None = Field(default=None, max_length=50)
    funeral_company: str | None = Field(default=None, max_length=255)
    notes: str | None = None

    @field_validator("place_number")
    @classmethod
    def validate_optional_place_number(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not PLACE_NUMBER_PATTERN.fullmatch(value):
            raise ValueError("Номер места может содержать только буквы, цифры и дефис")
        return value

    @model_validator(mode="after")
    def validate_map_burial_payload(self) -> "MapBurialCreateCommand":
        if self.deceased_birth_date and self.deceased_death_date and self.deceased_birth_date > self.deceased_death_date:
            raise ValueError("Дата рождения не может быть позже даты смерти")
        if self.deceased_death_date and self.burial_date and self.deceased_death_date > self.burial_date:
            raise ValueError("Дата захоронения не может быть раньше даты смерти")

        if self.existing_burial_place_id is not None:
            return self

        required_fields = {
            "place_number": self.place_number,
            "width_m": self.width_m,
            "height_m": self.height_m,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
        }
        missing = [field_name for field_name, value in required_fields.items() if value is None]
        if missing:
            missing_fields = ", ".join(missing)
            raise ValueError(f"Для нового места обязательны поля: {missing_fields}")

        if self.shape not in {"rectangle", "square"}:
            raise ValueError("Поддерживаются только формы rectangle и square")
        if self.shape == "square" and self.width != self.height:
            raise ValueError("Для формы square ширина и высота должны совпадать")
        if self.shape == "square" and self.width_m != self.height_m:
            raise ValueError("Для формы square ширина и длина в метрах должны совпадать")
        return self
