# DigiTrust — Voice-First Digital Asset Ownership Verification & Transfer

> **Prototype Disclaimer:** Identity verification in this repository is **simulated** for hackathon/demo evaluation using sample assets (e.g., `mounika.in`, `@mounika_creates`) and fictional users (`Mounika Sharma`, `Ravi Kumar`, `Ananya Rao`). No paid API keys are required.

## Core Modules
1. **Voice Assistant (`frontend/src/VoiceAssistant.jsx`)** — Multilingual speech-to-text & text-to-speech (`English`, `Telugu`, `Hindi`) using browser Web Speech API + Speech Synthesis, with text fallback and stateful multi-turn backend dialog control (`backend/services/voice_engine.py`).
2. **Digital Asset Management** — Register domains, social accounts, repositories, or software licenses with ownership details and proof document uploads (`SHA-256` checksummed).
3. **Ownership Verification** — Simulated prototype identity details, downloadable ownership evidence, and manual reviewer approval/rejection.
4. **Transfer & Consent** — Sender transfer conditions + confirmation, followed by recipient consent inbox (Accept / Reject).
5. **Transaction Tracking** — Filterable Pending, Accepted, Rejected, and Completed records with timestamped audit timelines.
6. **Dashboard** — KPI overview, verification status breakdown, recent transfer history, and live notification feed.

---

## Quick Start (Docker — Recommended)

```bash
docker compose up --build
```

Once running:
- **DigiTrust Dashboard (Frontend):** http://localhost:3000
- **FastAPI Swagger Docs (Backend):** http://localhost:8000/docs

---

## Local Development (Without Docker)

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Run Backend Tests
```bash
cd backend
pytest -v
```

---

## Voice Workflow Demo Example

1. User: *"I want to transfer my domain to Ravi."*
2. DigiTrust: *"Which domain would you like to transfer? Available: mounika.in, hydcraft.in."*
3. User: *"mounika.in."*
4. DigiTrust: *"You want to transfer mounika.in to Ravi. Is that correct?"*
5. User: *"Yes."*
6. DigiTrust creates the transfer in SQLite, opens **Transfer & Consent**, and speaks the confirmation.

---

## Deliverables Included
- Application Source (`frontend/`, `backend/`, `docker-compose.yml`)
- 8-Slide Pitch Deck PDF (`docs/DigiTrust_Pitch_Deck.pdf`)
- 3-Minute Demo Video Script (`docs/DEMO_VIDEO_SCRIPT.md`)
