import os
import sys
import tempfile
import pytest
from fastapi.testclient import TestClient

# Configure isolated temporary SQLite DB and upload dir before importing app
TEMP_DIR = tempfile.mkdtemp(prefix="digitrust_test_")
os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(TEMP_DIR, 'test.db')}"
os.environ["UPLOAD_DIR"] = os.path.join(TEMP_DIR, "uploads")

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_and_seeded_dashboard(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

    dash = client.get("/api/dashboard")
    assert dash.status_code == 200
    body = dash.json()
    assert body["total_assets"] >= 4
    assert body["completed_transfers"] >= 1
    assert len(body["notifications"]) >= 1


def test_asset_creation_and_proof_upload(client):
    res = client.post(
        "/api/assets",
        json={
            "name": "telugutech.in",
            "asset_type": "Domain",
            "identifier": "https://telugutech.in",
            "owner_name": "Mounika Sharma",
            "owner_email": "mounika.sharma@example.in",
            "ownership_details": "Registered domain for prototype test.",
        },
    )
    assert res.status_code == 201
    asset = res.json()
    asset_id = asset["id"]
    assert asset["verification_status"] == "unverified"

    upload = client.post(
        f"/api/assets/{asset_id}/proof",
        files={"file": ("registrar_receipt.txt", b"Sample domain ownership certificate", "text/plain")},
    )
    assert upload.status_code == 200
    updated = upload.json()
    assert updated["verification_status"] == "under_review"
    assert updated["proof_hash"] is not None

    dl = client.get(f"/api/assets/{asset_id}/proof")
    assert dl.status_code == 200
    assert b"Sample domain ownership certificate" in dl.content

    review = client.post(
        f"/api/verifications/{asset_id}/review",
        json={"decision": "verified", "notes": "Matched simulated ID."},
    )
    assert review.status_code == 200
    assert review.json()["verification_status"] == "verified"


def test_multiturn_voice_transfer_and_consent_lifecycle(client):
    sid = "pytest-voice-1"
    client.post(f"/api/voice/reset?session_id={sid}")

    turn1 = client.post(
        "/api/voice/turn",
        json={"session_id": sid, "text": "I want to transfer my domain to Ravi.", "language": "en"},
    )
    assert turn1.status_code == 200
    d1 = turn1.json()
    assert d1["recognized"] is True
    assert d1["step"] == "awaiting_asset"
    assert "domain" in d1["reply"].lower()

    turn2 = client.post(
        "/api/voice/turn",
        json={"session_id": sid, "text": "mounika.in.", "language": "en"},
    )
    assert turn2.status_code == 200
    d2 = turn2.json()
    assert d2["step"] == "awaiting_confirmation"
    assert d2["slots"]["recipient_name"] == "Ravi"
    assert "You want to transfer mounika.in to Ravi." in d2["reply"]

    turn3 = client.post(
        "/api/voice/turn",
        json={"session_id": sid, "text": "Yes.", "language": "en"},
    )
    assert turn3.status_code == 200
    d3 = turn3.json()
    assert d3["step"] == "idle"
    assert d3["action"]["type"] == "TRANSFER_CREATED"
    transfer_id = d3["action"]["transfer_id"]

    # Verify the transfer
    verify_res = client.post(
        f"/api/transfers/{transfer_id}/verify",
        json={"decision": "verified", "notes": "Verified sender domain proof."},
    )
    assert verify_res.status_code == 200
    assert verify_res.json()["status"] == "pending_consent"

    # Recipient accepts
    consent_res = client.post(
        f"/api/transfers/{transfer_id}/consent",
        json={"decision": "accept", "actor_name": "Ravi"},
    )
    assert consent_res.status_code == 200
    completed = consent_res.json()
    assert completed["status"] == "completed"
    assert completed["transfer_hash"] is not None

    # Timeline contains audit entries
    timeline = client.get(f"/api/transfers/{transfer_id}/timeline")
    assert timeline.status_code == 200
    assert len(timeline.json()) >= 3


def test_unclear_speech_and_multilingual_replies(client):
    unclear = client.post(
        "/api/voice/turn",
        json={"session_id": "err-session", "text": "uhh", "language": "en", "confidence": 0.2},
    )
    assert unclear.status_code == 200
    assert unclear.json()["recognized"] is False

    te_res = client.post(
        "/api/voice/turn",
        json={"session_id": "te-session", "text": "డాష్‌బోర్డ్ చూపించు", "language": "te"},
    )
    assert te_res.status_code == 200
    assert te_res.json()["action"]["route"] == "dashboard"

    hi_res = client.post(
        "/api/voice/turn",
        json={"session_id": "hi-session", "text": "डैशबोर्ड दिखाओ", "language": "hi"},
    )
    assert hi_res.status_code == 200
    assert hi_res.json()["action"]["route"] == "dashboard"
