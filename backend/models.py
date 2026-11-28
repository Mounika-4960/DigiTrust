from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    asset_type = Column(String(80), nullable=False)
    identifier = Column(String(200), nullable=False)
    owner_name = Column(String(120), nullable=False)
    owner_email = Column(String(150), nullable=False)
    owner_sim_id = Column(String(64), nullable=False, default="SIM-ID-IN-4821")
    ownership_details = Column(Text, nullable=False, default="")
    proof_filename = Column(String(255), nullable=True)
    proof_hash = Column(String(128), nullable=True)
    verification_status = Column(String(40), nullable=False, default="unverified")
    verification_notes = Column(Text, nullable=True)
    verified_by = Column(String(120), nullable=True)
    verified_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    transfers = relationship("Transfer", back_populates="asset", cascade="all, delete-orphan")


class Transfer(Base):
    __tablename__ = "transfers"

    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False)
    sender_name = Column(String(120), nullable=False)
    sender_email = Column(String(150), nullable=False)
    recipient_name = Column(String(120), nullable=False)
    recipient_email = Column(String(150), nullable=False)
    recipient_sim_id = Column(String(64), nullable=False, default="SIM-ID-IN-9034")
    conditions = Column(Text, nullable=False, default="Standard full ownership handover")
    sender_confirmed = Column(Boolean, default=True, nullable=False)
    verification_status = Column(String(40), nullable=False, default="pending")
    status = Column(String(40), nullable=False, default="pending_verification")
    rejection_reason = Column(Text, nullable=True)
    initiated_via = Column(String(30), nullable=False, default="manual")
    transfer_hash = Column(String(128), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    asset = relationship("Asset", back_populates="transfers")
    audit_events = relationship("AuditEvent", back_populates="transfer", cascade="all, delete-orphan")


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id = Column(Integer, primary_key=True, index=True)
    transfer_id = Column(Integer, ForeignKey("transfers.id"), nullable=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=True)
    actor = Column(String(120), nullable=False)
    action = Column(String(120), nullable=False)
    details = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    transfer = relationship("Transfer", back_populates="audit_events")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(30), nullable=False, default="info")
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
