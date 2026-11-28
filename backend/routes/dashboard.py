from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from database import get_db
from models import Asset, Notification, Transfer
from schemas import DashboardSummary
from services.audit_service import serialize_transfer

router = APIRouter(prefix="/api", tags=["dashboard"])


@router.get("/dashboard", response_model=DashboardSummary)
def get_dashboard_summary(db: Session = Depends(get_db)):
    total_assets = db.query(Asset).count()
    verified_assets = db.query(Asset).filter(Asset.verification_status == "verified").count()
    under_review_assets = db.query(Asset).filter(Asset.verification_status == "under_review").count()
    unverified_assets = db.query(Asset).filter(Asset.verification_status == "unverified").count()

    pending_transfers = db.query(Transfer).filter(
        Transfer.status.in_(["pending_verification", "pending_consent"])
    ).count()
    accepted_transfers = db.query(Transfer).filter(Transfer.status == "accepted").count()
    rejected_transfers = db.query(Transfer).filter(Transfer.status == "rejected").count()
    completed_transfers = db.query(Transfer).filter(Transfer.status == "completed").count()

    recent = (
        db.query(Transfer)
        .options(joinedload(Transfer.asset))
        .order_by(Transfer.updated_at.desc(), Transfer.id.desc())
        .limit(8)
        .all()
    )
    notifications = (
        db.query(Notification)
        .order_by(Notification.created_at.desc(), Notification.id.desc())
        .limit(12)
        .all()
    )

    return {
        "total_assets": total_assets,
        "verified_assets": verified_assets,
        "under_review_assets": under_review_assets,
        "unverified_assets": unverified_assets,
        "pending_transfers": pending_transfers,
        "accepted_transfers": accepted_transfers,
        "rejected_transfers": rejected_transfers,
        "completed_transfers": completed_transfers,
        "recent_transfers": [serialize_transfer(t) for t in recent],
        "notifications": notifications,
    }


@router.post("/notifications/{notification_id}/read")
def mark_notification_read(notification_id: int, db: Session = Depends(get_db)):
    note = db.query(Notification).filter(Notification.id == notification_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Notification not found")
    note.is_read = True
    db.commit()
    return {"status": "ok"}


@router.post("/notifications/read-all")
def mark_all_notifications_read(db: Session = Depends(get_db)):
    db.query(Notification).filter(Notification.is_read == False).update({"is_read": True})
    db.commit()
    return {"status": "ok"}
