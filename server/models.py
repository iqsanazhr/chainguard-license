from typing import Any, Optional
from pydantic import BaseModel, Field


class IssueLicenseRequest(BaseModel):
    holder_name: str = Field(..., min_length=2, max_length=120)
    holder_email: str = Field(..., min_length=3, max_length=160)
    product: str = Field(default="SecureNote Vault Pro", min_length=2, max_length=120)


class RevokeLicenseRequest(BaseModel):
    license_key: str = Field(..., min_length=4, max_length=64)
    reason: str = Field(default="Revoked by vendor authority", min_length=2, max_length=240)


class ActivateLicenseRequest(BaseModel):
    license_key: str = Field(..., min_length=4, max_length=64)
    device_hash: str = Field(..., min_length=8, max_length=128)
    device_label: Optional[str] = Field(default=None, max_length=120)
    client_nonce: Optional[str] = Field(default=None, max_length=128)


class VerifyLicenseRequest(BaseModel):
    license_key: str = Field(..., min_length=4, max_length=64)
    device_hash: str = Field(..., min_length=8, max_length=128)
    client_nonce: str = Field(..., min_length=4, max_length=128)


class TamperRequest(BaseModel):
    block_index: Optional[int] = Field(default=None, ge=1)
    tampered_reason: str = Field(
        default="UNAUTHORIZED_ATTACKER_MODIFICATION",
        max_length=200,
    )


class SignedVerificationEnvelope(BaseModel):
    payload: dict[str, Any]
    response_signature: str
    public_key_hex: str
