"""Health data on-chain verification endpoints (HealthDataRegistry)"""

from fastapi import APIRouter, HTTPException, Query
from loguru import logger

from app.core.health_data_registry import get_consent, get_record, has_valid_consent

router = APIRouter()


@router.get("/record/{record_id}")
async def get_health_record(record_id: str):
    """Fetch on-chain record metadata (hash + uri)."""
    try:
        record = get_record(record_id)
        return {
            "record_id": record_id,
            "patient": record.patient,
            "issuer": record.issuer,
            "data_hash": record.data_hash,
            "record_type": record.record_type,
            "uri": record.uri,
            "timestamp": record.timestamp,
        }
    except Exception as e:
        logger.error(f"Error fetching health record {record_id}: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/consent/check")
async def check_consent(
    patient: str = Query(...),
    insurer: str = Query(...),
    record_id: str = Query(...),
):
    """Return whether consent exists + is not expired."""
    try:
        allowed = has_valid_consent(patient, insurer, record_id)
        return {
            "patient": patient,
            "insurer": insurer,
            "record_id": record_id,
            "allowed": bool(allowed),
        }
    except Exception as e:
        logger.error(f"Error checking consent: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/consent")
async def read_consent(
    patient: str = Query(...),
    insurer: str = Query(...),
    record_id: str = Query(...),
):
    """Return raw consent details."""
    try:
        return get_consent(patient, insurer, record_id)
    except Exception as e:
        logger.error(f"Error reading consent: {e}")
        raise HTTPException(status_code=400, detail=str(e))
