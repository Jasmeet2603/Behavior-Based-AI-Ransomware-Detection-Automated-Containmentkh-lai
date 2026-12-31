from fastapi import FastAPI

from backend.database import Base, engine
from backend.routes.events import router
from backend.routes.risk import router as risk_router

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="AI Ransomware Defender API",
    description="Endpoint telemetry and security monitoring",
    version="0.1.0"
)


app.include_router(router)

app.include_router(risk_router)

@app.get("/")
def root():
    return {
        "project": "AI Ransomware Defender",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }