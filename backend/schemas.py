from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AssetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    asset_type: str = Field(..., min_length=1, max_length=80)
    identifier: str = Field(..., min_length=1, max_length=200)
    owner_name: str = Field(..., min_length=1, max_length=120)
    owner_email: str = Field(..., min_length=3, max_length=150)
    owner_sim_id: str = Field(default="SIM-ID-IN-4821", max_length=64)
    ownership_details: str = Field(default="")


class AssetOut(BaseModel):
    id: int
    name: str
    asset_type: str
    identifier: str
    owner_name: str
    owner_email: str
    owner_sim_id: str
    ownership_details: str
    proof_filename: Optional[str] = None
    proof_hash: Optional[str] = None
    verification_status: str
    verification_notes: Optional[str] = None
    verified_by: Optional[str] = None
    verified_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class VerificationReviewRequest(BaseModel):
    decision: str = Field(..., pattern="^(verified|rejected|under_review)$")
    reviewer_name: str = Field(default="DigiTrust Verifier (Simulated)")
    notes: str = Field(default="")


class TransferCreate(BaseModel):
    asset_id: int
    sender_name: Optional[str] = None
    sender_email: Optional[str] = None
    recipient_name: str = Field(..., min_length=1, max_length=120)
    recipient_email: str = Field(default="ravi.kumar@example.in", max_length=150)
    recipient_sim_id: str = Field(default="SIM-ID-IN-9034", max_length=64)
    conditions: str = Field(default="Full ownership transfer upon verification and recipient consent.")
    sender_confirmed: bool = True
    initiated_via: str = Field(default="manual")


class TransferConsentRequest(BaseModel):
    decision: str = Field(..., pattern="^(accept|reject)$")
    actor_name: Optional[str] = None
    reason: Optional[str] = None


class AuditEventOut(BaseModel):
    id: int
    transfer_id: Optional[int] = None
    asset_id: Optional[int] = None
    actor: str
    action: str
    details: str
    created_at: datetime

    class Config:
        from_attributes = True


class TransferOut(BaseModel):
    id: int
    asset_id: int
    asset_name: Optional[str] = None
    asset_type: Optional[str] = None
    sender_name: str
    sender_email: str
    recipient_name: str
    recipient_email: str
    recipient_sim_id: str
    conditions: str
    sender_confirmed: bool
    verification_status: str
    status: str
    rejection_reason: Optional[str] = None
    initiated_via: str
    transfer_hash: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NotificationOut(BaseModel):
    id: int
    title: str
    message: str
    category: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class DashboardSummary(BaseModel):
    total_assets: int
    verified_assets: int
    under_review_assets: int
    unverified_assets: int
    pending_transfers: int
    accepted_transfers: int
    rejected_transfers: int
    completed_transfers: int
    recent_transfers: List[TransferOut]
    notifications: List[NotificationOut]


class VoiceTurnRequest(BaseModel):
    session_id: str = Field(default="default-session")
    text: str = Field(default="")
    language: str = Field(default="en")
    confidence: Optional[float] = Field(default=None)


class VoiceTurnResponse(BaseModel):
    session_id: str
    language: str
    recognized: bool
    reply: str
    step: str
    intent: Optional[str] = None
    slots: Dict[str, Any] = Field(default_factory=dict)
    action: Optional[Dict[str, Any]] = None
    suggestions: List[str] = Field(default_factory=list)
