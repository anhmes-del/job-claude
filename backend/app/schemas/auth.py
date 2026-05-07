from __future__ import annotations

from pydantic import BaseModel, EmailStr


class LoginIn(BaseModel):
    email: str
    password: str


class RegisterIn(BaseModel):
    email: EmailStr
    password: str
    full_name: str = ""


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict
