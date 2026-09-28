from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.identification import IdentificationRequest, IdentificationResponse, ConfirmDiscoveryRequest, DiscoveryResult
from app.services.ai_identification_service import get_vision_provider
from app.services.collection_service import CollectionService
from app.seed.seed_data import DEMO_USER_ID
from app.core.config import settings

router = APIRouter()

@router.post("/identify", response_model=IdentificationResponse)
def identify_vehicle(request: IdentificationRequest, db: Session = Depends(get_db)):
    """
    Simulates or executes AI computer vision on an automotive photo.
    Returns structured identification, confidence score, matched vehicle, and candidate alternatives.
    """
    provider = get_vision_provider(settings.AI_VISION_PROVIDER, settings.AI_API_KEY)
    try:
        response = provider.identify_vehicle(
            db=db,
            image_base64=request.image_base64,
            image_url=request.image_url,
            preferred_vehicle_id=request.preferred_vehicle_id,
            force_low_confidence=request.force_low_confidence or False
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/capture/confirm", response_model=DiscoveryResult)
def confirm_capture(request: ConfirmDiscoveryRequest, db: Session = Depends(get_db)):
    """
    Confirms identification, stores encounter with privacy-preserving location,
    updates user's collection, awards XP, and triggers achievements.
    """
    try:
        result = CollectionService.record_capture(
            db=db,
            user_id=DEMO_USER_ID,
            request=request
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
