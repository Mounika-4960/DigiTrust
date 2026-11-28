from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Asset, utc_now
from schemas import AssetOut, VerificationReviewRequest
from services.audit_service import create_notification, record_audit

router = APIRouter(prefix="/api/verifications", tags=["verifications"])


@router.get("", response_model=List[AssetOut])
def list_verification_queue(db: Session = Depends(get_db)):
    return db.query(Asset).order_by(Asset.created_at.desc(), Asset.id.desc()).all()


@router.post("/{asset_id}/review", response_model=AssetOut)
def review_asset_ownership(
    asset_id: int,
    payload: VerificationReviewRequest,
    db: Session = Depends(get_db),
):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    asset.verification_status = payload.decision
    asset.verified_by = payload.reviewer_name
    asset.verification_notes = payload.notes.strip() or f"Manual prototype review marked as {payload.decision}."
    asset.verified_at = utc_now() if payload.decision == "verified" else None

    record_audit(
        db,
        actor=payload.reviewer_name,
        action=f"Asset Verification: {payload.decision.title()}",
        details=f"{asset.name} marked '{payload.decision}'. Notes: {asset.verification_notes}",
        asset_id=asset.id,
    )
    create_notification(
        db,
        title=f"Ownership {payload.decision.replace('_', ' ').title()}",
        message=f"{asset.name} verification status updated to {payload.decision} (Simulated Prototype).",
        category="success" if payload.decision == "verified" else "warning",
    )
    db.commit()
    db.refresh(asset)
    return asset
