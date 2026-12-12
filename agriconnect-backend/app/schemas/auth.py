import re
import uuid
from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, field_validator, model_validator


# ─── Shared user info returned in token response ──────────────────────────────
class UserInfo(BaseModel):
    id: uuid.UUID
    name: str
    email: str
    role: str
    is_approved: Optional[bool] = None
    profile_image: Optional[str] = None

    model_config = {"from_attributes": True}


# ─── Token response ───────────────────────────────────────────────────────────
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserInfo


# ─── Farmer registration ──────────────────────────────────────────────────────
class FarmerRegisterRequest(BaseModel):
    name: str
    mobile: str
    email: EmailStr
    password: str
    confirm_password: str
    farm_name: Optional[str] = None
    farm_address: Optional[str] = None
    village: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    aadhaar_number: Optional[str] = None
    bank_account: Optional[str] = None
    ifsc_code: Optional[str] = None
    upi_id: Optional[str] = None

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, v: str) -> str:
        if not re.match(r"^[6-9]\d{9}$", v):
            raise ValueError("Invalid Indian mobile number (10 digits, starts with 6-9)")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v

    @model_validator(mode="after")
    def passwords_match(self) -> "FarmerRegisterRequest":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


# ─── Customer registration ────────────────────────────────────────────────────
class CustomerRegisterRequest(BaseModel):
    name: str
    phone: str
    email: EmailStr
    password: str
    confirm_password: str
    address: Optional[str] = None
    pincode: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        if not re.match(r"^[6-9]\d{9}$", v):
            raise ValueError("Invalid Indian mobile number")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v

    @model_validator(mode="after")
    def passwords_match(self) -> "CustomerRegisterRequest":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


# ─── Register response ────────────────────────────────────────────────────────
class RegisterResponse(BaseModel):
    user_id: uuid.UUID
    message: str


# ─── OTP verification ─────────────────────────────────────────────────────────
class OTPVerifyRequest(BaseModel):
    user_id: uuid.UUID
    user_type: Literal["farmer", "customer"]
    otp: str


# ─── Login ────────────────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    identifier: str       # email OR mobile
    password: str
    role: Literal["farmer", "customer", "admin"]


# ─── Forgot / Reset password ──────────────────────────────────────────────────
class ForgotPasswordRequest(BaseModel):
    mobile: str
    role: Literal["farmer", "customer"]

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, v: str) -> str:
        if not re.match(r"^[6-9]\d{9}$", v):
            raise ValueError("Invalid mobile number")
        return v


class ResetPasswordRequest(BaseModel):
    mobile: str
    role: Literal["farmer", "customer"]
    otp: str
    new_password: str
    confirm_password: str

    @model_validator(mode="after")
    def passwords_match(self) -> "ResetPasswordRequest":
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


# ─── Resend OTP ───────────────────────────────────────────────────────────────
class ResendOTPRequest(BaseModel):
    user_id: uuid.UUID
    user_type: Literal["farmer", "customer"]


# ─── FCM token update ─────────────────────────────────────────────────────────
class FcmTokenRequest(BaseModel):
    fcm_token: str
