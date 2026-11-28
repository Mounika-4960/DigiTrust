from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas import VoiceTurnRequest, VoiceTurnResponse
from services.voice_engine import process_voice_turn, reset_session

router = APIRouter(prefix="/api/voice", tags=["voice"])


@router.post("/turn", response_model=VoiceTurnResponse)
def handle_voice_turn(payload: VoiceTurnRequest, db: Session = Depends(get_db)):
    return process_voice_turn(
        db=db,
        session_id=payload.session_id,
        raw_text=payload.text,
        language=payload.language,
        confidence=payload.confidence,
    )


@router.post("/reset")
def reset_voice_session(session_id: str = "default-session"):
    reset_session(session_id)
    return {"status": "ok", "session_id": session_id}
