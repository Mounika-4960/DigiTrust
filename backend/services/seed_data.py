import os
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from models import Asset, AuditEvent, Notification, Transfer
from services.audit_service import sha256_bytes, sha256_text

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")


def _ensure_sample_proof(filename: str, content: str) -> str:
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, filename)
    raw = content.encode("utf-8")
    if not os.path.exists(file_path):
        with open(file_path, "wb") as f:
            f.write(raw)
    return sha256_bytes(raw)


def seed_database(db: Session) -> None:
    """Populate initial prototype sample assets, transfers, and notifications if empty."""
    if db.query(Asset).count() > 0:
        return

    now = datetime.now(timezone.utc)

    proof_domain_hash = _ensure_sample_proof(
        "mounika_in_registrar_certificate.txt",
        "SIMULATED DOMAIN REGISTRATION PROOF\n"
        "Domain: mounika.in\n"
        "Registrar: NIXI Accredited Sample Registrar\n"
        "Registrant: Mounika Sharma (SIM-ID-IN-4821)\n"
        "Status: Active | DNSSEC Enabled\n"
        "Note: Fictional prototype evidence for DigiTrust demonstration.\n",
    )
    proof_youtube_hash = _ensure_sample_proof(
        "mounika_creates_channel_ownership.txt",
        "SIMULATED CREATOR CHANNEL PROOF\n"
        "Channel: @mounika_creates\n"
        "Owner: Mounika Sharma (SIM-ID-IN-4821)\n"
        "Subscribers: 48,500 | Monetization: Active\n"
        "Note: Fictional prototype evidence for DigiTrust demonstration.\n",
    )
    proof_repo_hash = _ensure_sample_proof(
        "invoice_kit_repo_ownership.txt",
        "SIMULATED REPOSITORY OWNERSHIP PROOF\n"
        "Repository: github.com/mounika/invoice-kit\n"
        "Primary Maintainer: Mounika Sharma (SIM-ID-IN-4821)\n"
        "License: MIT\n",
    )

    asset_domain = Asset(
        name="mounika.in",
        asset_type="Domain",
        identifier="https://mounika.in",
        owner_name="Mounika Sharma",
        owner_email="mounika.sharma@example.in",
        owner_sim_id="SIM-ID-IN-4821",
        ownership_details="NIXI .IN domain registered in 2022. Auth/EPP code ready for verified handover.",
        proof_filename="mounika_in_registrar_certificate.txt",
        proof_hash=proof_domain_hash,
        verification_status="verified",
        verification_notes="Simulated domain registrar certificate matched with sender identity.",
        verified_by="DigiTrust Verifier (Simulated)",
        verified_at=now - timedelta(days=2),
        created_at=now - timedelta(days=10),
    )

    asset_channel = Asset(
        name="@mounika_creates",
        asset_type="Social Account",
        identifier="youtube.com/@mounika_creates",
        owner_name="Mounika Sharma",
        owner_email="mounika.sharma@example.in",
        owner_sim_id="SIM-ID-IN-4821",
        ownership_details="Tech & Telugu creator channel with 48.5K subscribers and brand kit.",
        proof_filename="mounika_creates_channel_ownership.txt",
        proof_hash=proof_youtube_hash,
        verification_status="verified",
        verification_notes="Simulated creator studio screenshot & ID verified.",
        verified_by="DigiTrust Verifier (Simulated)",
        verified_at=now - timedelta(days=1),
        created_at=now - timedelta(days=8),
    )

    asset_repo = Asset(
        name="invoice-kit",
        asset_type="Code Repository",
        identifier="github.com/mounika/invoice-kit",
        owner_name="Mounika Sharma",
        owner_email="mounika.sharma@example.in",
        owner_sim_id="SIM-ID-IN-4821",
        ownership_details="GST invoicing SaaS starter template & customer docs.",
        proof_filename="invoice_kit_repo_ownership.txt",
        proof_hash=proof_repo_hash,
        verification_status="under_review",
        verification_notes="Awaiting manual prototype reviewer approval.",
        created_at=now - timedelta(days=5),
    )

    asset_license = Asset(
        name="DesignSuite Pro Team",
        asset_type="Software License",
        identifier="LIC-IND-77412-PRO",
        owner_name="Mounika Sharma",
        owner_email="mounika.sharma@example.in",
        owner_sim_id="SIM-ID-IN-4821",
        ownership_details="Annual 5-seat commercial design license transferable to agency team.",
        verification_status="unverified",
        created_at=now - timedelta(days=3),
    )

    asset_old_domain = Asset(
        name="hydcraft.in",
        asset_type="Domain",
        identifier="https://hydcraft.in",
        owner_name="Kiran Reddy",
        owner_email="kiran.reddy@example.in",
        owner_sim_id="SIM-ID-IN-6612",
        ownership_details="Transferred to Kiran Reddy after full DNS & registrar handover.",
        proof_filename="mounika_in_registrar_certificate.txt",
        proof_hash=proof_domain_hash,
        verification_status="verified",
        verification_notes="Completed prototype verification.",
        verified_by="DigiTrust Verifier (Simulated)",
        verified_at=now - timedelta(days=6),
        created_at=now - timedelta(days=15),
    )

    db.add_all([asset_domain, asset_channel, asset_repo, asset_license, asset_old_domain])
    db.flush()

    t_completed = Transfer(
        asset_id=asset_old_domain.id,
        sender_name="Mounika Sharma",
        sender_email="mounika.sharma@example.in",
        recipient_name="Kiran Reddy",
        recipient_email="kiran.reddy@example.in",
        recipient_sim_id="SIM-ID-IN-6612",
        conditions="Transfer full domain DNS + EPP authorization code within 24 hours.",
        sender_confirmed=True,
        verification_status="verified",
        status="completed",
        initiated_via="voice",
        transfer_hash=sha256_text(f"completed-{asset_old_domain.id}-kiran"),
        created_at=now - timedelta(days=6),
        updated_at=now - timedelta(days=5),
        completed_at=now - timedelta(days=5),
    )

    t_pending = Transfer(
        asset_id=asset_channel.id,
        sender_name="Mounika Sharma",
        sender_email="mounika.sharma@example.in",
        recipient_name="Ananya Rao",
        recipient_email="ananya.rao@example.in",
        recipient_sim_id="SIM-ID-IN-3390",
        conditions="Co-owner transition with 7-day sponsor notification clause.",
        sender_confirmed=True,
        verification_status="verified",
        status="pending_consent",
        initiated_via="manual",
        created_at=now - timedelta(hours=12),
        updated_at=now - timedelta(hours=8),
    )

    t_rejected = Transfer(
        asset_id=asset_license.id,
        sender_name="Mounika Sharma",
        sender_email="mounika.sharma@example.in",
        recipient_name="Vikram Nair",
        recipient_email="vikram.nair@example.in",
        recipient_sim_id="SIM-ID-IN-1189",
        conditions="Transfer remaining 6 months of seat license.",
        sender_confirmed=True,
        verification_status="rejected",
        status="rejected",
        rejection_reason="Proof invoice missing seat transfer authorization.",
        initiated_via="manual",
        created_at=now - timedelta(days=2),
        updated_at=now - timedelta(days=1),
    )

    db.add_all([t_completed, t_pending, t_rejected])
    db.flush()

    db.add_all([
        AuditEvent(
            transfer_id=t_completed.id,
            asset_id=asset_old_domain.id,
            actor="Mounika Sharma",
            action="Transfer Initiated (Voice)",
            details="Voice command initiated transfer of hydcraft.in to Kiran Reddy.",
            created_at=now - timedelta(days=6),
        ),
        AuditEvent(
            transfer_id=t_completed.id,
            asset_id=asset_old_domain.id,
            actor="DigiTrust Verifier (Simulated)",
            action="Ownership Verified",
            details="Registrar proof validated under simulated prototype verification.",
            created_at=now - timedelta(days=6) + timedelta(hours=2),
        ),
        AuditEvent(
            transfer_id=t_completed.id,
            asset_id=asset_old_domain.id,
            actor="Kiran Reddy",
            action="Recipient Accepted & Completed",
            details="Recipient accepted terms; ownership record updated to Kiran Reddy.",
            created_at=now - timedelta(days=5),
        ),
        AuditEvent(
            transfer_id=t_pending.id,
            asset_id=asset_channel.id,
            actor="Mounika Sharma",
            action="Transfer Initiated",
            details="Initiated transfer of @mounika_creates to Ananya Rao.",
            created_at=now - timedelta(hours=12),
        ),
        AuditEvent(
            transfer_id=t_pending.id,
            asset_id=asset_channel.id,
            actor="DigiTrust Verifier (Simulated)",
            action="Ownership Verified",
            details="Verified creator evidence. Waiting for Ananya Rao's consent.",
            created_at=now - timedelta(hours=8),
        ),
    ])

    db.add_all([
        Notification(
            title="Prototype Mode Active",
            message="Identity verification is simulated with sample assets (e.g., mounika.in) and fictional users.",
            category="info",
            created_at=now - timedelta(days=1),
        ),
        Notification(
            title="Awaiting Recipient Consent",
            message="@mounika_creates transfer to Ananya Rao is verified and awaiting recipient decision.",
            category="warning",
            created_at=now - timedelta(hours=8),
        ),
        Notification(
            title="Transfer Completed",
            message="hydcraft.in ownership was successfully transferred to Kiran Reddy.",
            category="success",
            created_at=now - timedelta(days=5),
        ),
    ])

    db.commit()
