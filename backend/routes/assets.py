import os
import re
from typing import List
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from database import get_db
from models import Asset
from schemas import AssetCreate, AssetOut
from services.audit_service import create_notification, record_audit, sha256_bytes

router = APIRouter(prefix="/api/assets", tags=["assets"])
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")


@router.get("", response_model=List[AssetOut])
def list_assets(db: Session = Depends(get_db)):
    return db.query(Asset).order_by(Asset.created_at.desc(), Asset.id.desc()).all()


@router.post("", response_model=AssetOut, status_code=201)
def create_asset(payload: AssetCreate, db: Session = Depends(get_db)):
    asset = Asset(
        name=payload.name.strip(),
        asset_type=payload.asset_type.strip(),
        identifier=payload.identifier.strip(),
        owner_name=payload.owner_name.strip(),
        owner_email=payload.owner_email.strip(),
        owner_sim_id=payload.owner_sim_id.strip() or "SIM-ID-IN-4821",
        ownership_details=payload.ownership_details.strip(),
        verification_status="unverified",
    )
    db.add(asset)
    db.flush()
    record_audit(
        db,
        actor=asset.owner_name,
        action="Asset Registered",
        details=f"Registered {asset.asset_type} asset '{asset.name}' ({asset.identifier}).",
        asset_id=asset.id,
    )
    create_notification(
        db,
        title="New Asset Added",
        message=f"{asset.name} ({asset.asset_type}) was added. Upload proof to begin verification.",
        category="info",
    )
    db.commit()
    db.refresh(asset)
    return asset


@router.post("/{asset_id}/proof", response_model=AssetOut)
async def upload_proof_document(
    asset_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded proof file is empty")
    if len(raw_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Proof document must be 10 MB or smaller")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    safe_base = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(file.filename or "proof.txt"))
    stored_name = f"asset_{asset_id}_{safe_base}"
    dest_path = os.path.join(UPLOAD_DIR, stored_name)
    with open(dest_path, "wb") as f:
        f.write(raw_bytes)

    digest = sha256_bytes(raw_bytes)
    asset.proof_filename = stored_name
    asset.proof_hash = digest
    asset.verification_status = "under_review"
    asset.verification_notes = "Proof uploaded; awaiting manual prototype verification."

    record_audit(
        db,
        actor=asset.owner_name,
        action="Ownership Proof Uploaded",
        details=f"Uploaded proof '{stored_name}' (SHA-256: {digest[:16]}...).",
        asset_id=asset.id,
    )
    create_notification(
        db,
        title="Proof Uploaded",
        message=f"Verification evidence uploaded for {asset.name}. Status moved to Under Review.",
        category="info",
    )
    db.commit()
    db.refresh(asset)
    return asset


@router.get("/{asset_id}/proof")
def download_proof_document(asset_id: int, db: Session = Depends(get_db)):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset or not asset.proof_filename:
        raise HTTPException(status_code=404, detail="Proof document not found")

    file_path = os.path.join(UPLOAD_DIR, asset.proof_filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Stored proof file missing on server")

    return FileResponse(path=file_path, filename=asset.proof_filename)
