from fastapi import APIRouter

router = APIRouter()

@router.get("/actuator/health")
def health_check() -> dict:
    """Health check endpoint."""
    return {"status": "healthy", "service": "SmartLoad Optimization API"}