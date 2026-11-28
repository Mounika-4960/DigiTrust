import hashlib
from sqlalchemy.orm import Session
from models import AuditEvent, Notification, Transfer


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def record_audit(
    db: Session,
    actor: str,
    action: str,
    details: str,
    transfer_id: int | None = None,
    asset_id: int | None = None,
) -> AuditEvent:
    event = AuditEvent(
        transfer_id=transfer_id,
        asset_id=asset_id,
        actor=actor,
        action=action,
        details=details,
    )
    db.add(event)
    return event


def create_notification(
    db: Session,
    title: str,
    message: str,
    category: str = "info",
) -> Notification:
    note = Notification(
        title=title,
        message=message,
        category=category,
        is_read=False,
    )
    db.add(note)
    return note


def serialize_transfer(transfer: Transfer) -> dict:
    return {
        "id": transfer.id,
        "asset_id": transfer.asset_id,
        "asset_name": transfer.asset.name if transfer.asset else None,
        "asset_type": transfer.asset.asset_type if transfer.asset else None,
        "sender_name": transfer.sender_name,
        "sender_email": transfer.sender_email,
        "recipient_name": transfer.recipient_name,
        "recipient_email": transfer.recipient_email,
        "recipient_sim_id": transfer.recipient_sim_id,
        "conditions": transfer.conditions,
        "sender_confirmed": transfer.sender_confirmed,
        "verification_status": transfer.verification_status,
        "status": transfer.status,
        "rejection_reason": transfer.rejection_reason,
        "initiated_via": transfer.initiated_via,
        "transfer_hash": transfer.transfer_hash,
        "created_at": transfer.created_at,
        "updated_at": transfer.updated_at,
        "completed_at": transfer.completed_at,
    }
