from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from database import get_db
from models import Asset, AuditEvent, Transfer, utc_now
from schemas import AuditEventOut, TransferConsentRequest, TransferCreate, TransferOut, VerificationReviewRequest
from services.audit_service import create_notification, record_audit, serialize_transfer, sha256_text

router = APIRouter(prefix="/api/transfers", tags=["transfers"])


@router.get("", response_model=List[TransferOut])
def list_transfers(status: Optional[str] = Query(default=None), db: Session = Depends(get_db)):
    query = db.query(Transfer).options(joinedload(Transfer.asset)).order_by(Transfer.created_at.desc(), Transfer.id.desc())
    if status:
        if status == "pending":
            query = query.filter(Transfer.status.in_(["pending_verification", "pending_consent"]))
        else:
            query = query.filter(Transfer.status == status)
    return [serialize_transfer(t) for t in query.all()]


@router.post("", response_model=TransferOut, status_code=201)
def create_transfer(payload: TransferCreate, db: Session = Depends(get_db)):
    asset = db.query(Asset).filter(Asset.id == payload.asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    if not payload.sender_confirmed:
        raise HTTPException(status_code=400, detail="Sender confirmation is required")

    transfer = Transfer(
        asset_id=asset.id,
        sender_name=payload.sender_name or asset.owner_name,
        sender_email=payload.sender_email or asset.owner_email,
        recipient_name=payload.recipient_name.strip(),
        recipient_email=payload.recipient_email.strip(),
        recipient_sim_id=payload.recipient_sim_id.strip() or "SIM-ID-IN-9034",
        conditions=payload.conditions.strip(),
        sender_confirmed=payload.sender_confirmed,
        verification_status="pending",
        status="pending_verification",
        initiated_via=payload.initiated_via,
        transfer_hash=sha256_text(f"{asset.id}-{payload.recipient_name}-{utc_now().isoformat()}"),
    )
    db.add(transfer)
    db.flush()

    record_audit(
        db,
        actor=transfer.sender_name,
        action=f"Transfer Initiated ({transfer.initiated_via.title()})",
        details=f"Initiated transfer #{transfer.id} of {asset.name} to {transfer.recipient_name}.",
        transfer_id=transfer.id,
        asset_id=asset.id,
    )
    create_notification(
        db,
        title="Transfer Request Created",
        message=f"Transfer #{transfer.id} for {asset.name} to {transfer.recipient_name} is awaiting verification.",
        category="info",
    )
    db.commit()
    db.refresh(transfer)
    transfer.asset = asset
    return serialize_transfer(transfer)


@router.post("/{transfer_id}/verify", response_model=TransferOut)
def verify_transfer(
    transfer_id: int,
    payload: VerificationReviewRequest,
    db: Session = Depends(get_db),
):
    transfer = db.query(Transfer).options(joinedload(Transfer.asset)).filter(Transfer.id == transfer_id).first()
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")

    if payload.decision == "verified":
        transfer.verification_status = "verified"
        transfer.status = "pending_consent"
        if transfer.asset and transfer.asset.verification_status != "verified":
            transfer.asset.verification_status = "verified"
            transfer.asset.verified_by = payload.reviewer_name
            transfer.asset.verified_at = utc_now()
        msg = f"Transfer #{transfer.id} verified. Now awaiting {transfer.recipient_name}'s consent."
        cat = "success"
    elif payload.decision == "rejected":
        transfer.verification_status = "rejected"
        transfer.status = "rejected"
        transfer.rejection_reason = payload.notes or "Ownership verification failed during prototype review."
        msg = f"Transfer #{transfer.id} failed ownership verification."
        cat = "error"
    else:
        transfer.verification_status = "under_review"
        transfer.status = "pending_verification"
        msg = f"Transfer #{transfer.id} placed under review."
        cat = "warning"

    record_audit(
        db,
        actor=payload.reviewer_name,
        action=f"Transfer Verification: {payload.decision.title()}",
        details=msg + (f" Notes: {payload.notes}" if payload.notes else ""),
        transfer_id=transfer.id,
        asset_id=transfer.asset_id,
    )
    create_notification(
        db,
        title="Transfer Verification Updated",
        message=msg,
        category=cat,
    )
    db.commit()
    db.refresh(transfer)
    return serialize_transfer(transfer)


@router.post("/{transfer_id}/consent", response_model=TransferOut)
def recipient_consent(
    transfer_id: int,
    payload: TransferConsentRequest,
    db: Session = Depends(get_db),
):
    transfer = db.query(Transfer).options(joinedload(Transfer.asset)).filter(Transfer.id == transfer_id).first()
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    if transfer.status not in ("pending_consent", "accepted"):
        raise HTTPException(
            status_code=400,
            detail=f"Transfer cannot receive consent while in '{transfer.status}' state. Verify ownership first.",
        )

    actor = payload.actor_name or transfer.recipient_name
    if payload.decision == "accept":
        transfer.status = "completed"
        transfer.completed_at = utc_now()
        transfer.transfer_hash = sha256_text(
            f"completed-{transfer.id}-{transfer.asset_id}-{transfer.recipient_name}-{transfer.completed_at.isoformat()}"
        )
        if transfer.asset:
            transfer.asset.owner_name = transfer.recipient_name
            transfer.asset.owner_email = transfer.recipient_email
            transfer.asset.owner_sim_id = transfer.recipient_sim_id
        record_audit(
            db,
            actor=actor,
            action="Recipient Accepted & Completed",
            details=f"{actor} accepted conditions. Digital asset ownership transferred to {transfer.recipient_name}.",
            transfer_id=transfer.id,
            asset_id=transfer.asset_id,
        )
        create_notification(
            db,
            title="Transfer Completed",
            message=f"{transfer.asset.name if transfer.asset else 'Asset'} ownership transferred to {transfer.recipient_name}.",
            category="success",
        )
    else:
        transfer.status = "rejected"
        transfer.rejection_reason = payload.reason or "Recipient declined the transfer terms."
        record_audit(
            db,
            actor=actor,
            action="Recipient Rejected Transfer",
            details=f"{actor} rejected transfer #{transfer.id}. Reason: {transfer.rejection_reason}",
            transfer_id=transfer.id,
            asset_id=transfer.asset_id,
        )
        create_notification(
            db,
            title="Transfer Rejected",
            message=f"{transfer.recipient_name} declined transfer #{transfer.id} for {transfer.asset.name if transfer.asset else 'asset'}.",
            category="warning",
        )

    db.commit()
    db.refresh(transfer)
    return serialize_transfer(transfer)


@router.get("/{transfer_id}/timeline", response_model=List[AuditEventOut])
def get_transfer_timeline(transfer_id: int, db: Session = Depends(get_db)):
    events = (
        db.query(AuditEvent)
        .filter(AuditEvent.transfer_id == transfer_id)
        .order_by(AuditEvent.created_at.asc(), AuditEvent.id.asc())
        .all()
    )
    return events
