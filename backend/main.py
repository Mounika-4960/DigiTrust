import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import Base, SessionLocal, engine
from routes import assets, dashboard, transfers, verifications, voice
from services.seed_data import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="DigiTrust API",
    description="Voice-First Digital Asset Ownership Verification & Transfer Platform (Prototype)",
    version="1.0.0",
    lifespan=lifespan,
)

cors_origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router)
app.include_router(assets.router)
app.include_router(verifications.router)
app.include_router(transfers.router)
app.include_router(voice.router)


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": "DigiTrust Backend", "verification_mode": "simulated_prototype"}
