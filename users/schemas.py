from typing import Optional

from ninja import Schema
from pydantic import field_validator
from phonenumber_field.phonenumber import PhoneNumber


class RegisterSchemas(Schema):
    username: str
    password: str
    password_confirm: str
    email: Optional[str] = None
    phone_number: Optional[str] = None
    telegram_name: Optional[str] = None

    @field_validator('phone_number')
    @classmethod
    def validate_phone(cls, phone_number: str) -> str:
        try:
            phone_number = PhoneNumber.from_string(phone_number, region="RU")
            return str(phone_number)
        except Exception as e:
            raise ValueError("Неверный номер телефона") from e


class LoginSchemas(Schema):
    username: str
    password: str


class TokenSchemas(Schema):
    access: str
    refresh: str


class UserGetSchemas(Schema):
    username: str
    email: Optional[str] = None
    phone_number: Optional[str] = None
    telegram_name: Optional[str] = None
    is_staff: bool
    is_active: bool

    @field_validator('phone_number', mode='before')
    @classmethod
    def normalize_phone(cls, phone_number):
        if isinstance(phone_number, PhoneNumber):
            return str(phone_number.as_e164) if phone_number else None
        return phone_number