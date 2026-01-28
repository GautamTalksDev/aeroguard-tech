"""
Audio Alerts API - ElevenLabs Integration
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from typing import Dict, Any
import base64
<<<<<<< HEAD
from datetime import datetime, timedelta, timezone
=======
from datetime import datetime, timedelta
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

from services.elevenlabs_service import ElevenLabsService
from services.mongodb_service import MongoDBService
from services.audit_service import AuditService

router = APIRouter()

elevenlabs_service = ElevenLabsService()
mongodb_service = MongoDBService()
audit_service = AuditService(mongodb_service)

# Rate limiting: track last alert time
_last_alert_time: Dict[str, datetime] = {}
_rate_limit_seconds = 10


@router.post("/generate/{incident_id}")
async def generate_alert_audio(incident_id: str):
    """
    Generate audio alert for an incident using ElevenLabs TTS
    """
    # Rate limiting check
<<<<<<< HEAD
    now = datetime.now(timezone.utc)
=======
    now = datetime.utcnow()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    if incident_id in _last_alert_time:
        time_since_last = (now - _last_alert_time[incident_id]).total_seconds()
        if time_since_last < _rate_limit_seconds:
            return {
                "status": "rate_limited",
                "message": f"Alert for this incident was generated {int(time_since_last)}s ago. Please wait {_rate_limit_seconds - int(time_since_last)}s.",
                "retry_after": _rate_limit_seconds - int(time_since_last)
            }
    
    try:
        # Get incident details
        incident = await mongodb_service.get_incident(incident_id)
        if not incident:
            raise HTTPException(status_code=404, detail="Incident not found")
        
        # Build alert text
        severity = incident.get("severity", "unknown").upper()
        title = incident.get("title", "Unknown incident")
        alert_text = f"Alert: {severity} severity incident. {title}. Immediate attention required."
        
        # Generate audio
        result = await elevenlabs_service.text_to_speech(alert_text)
        
        if result["status"] in ["success", "mock"]:
            # Update rate limit
            _last_alert_time[incident_id] = now
            
            # Log to audit
            await audit_service.log_action(
                action_type="audio_alert_generated",
                actor={"actor_id": "elevenlabs_service", "actor_type": "system", "role": "service"},
                description=f"Generated audio alert for incident {incident_id}",
                resource_id=incident_id,
                resource_type="incident",
                metadata={
                    "provider": "elevenlabs",
                    "latency_ms": result.get("latency_ms"),
                    "request_id": result.get("request_id"),
                    "text_length": result.get("text_length"),
                    "voice_id": result.get("voice_id"),
                    "status": result["status"]
                }
            )
            
            # Return audio as base64 for easy transmission
            audio_base64 = base64.b64encode(result["audio_data"]).decode('utf-8')
            
            return {
                "status": "success",
                "incident_id": incident_id,
                "audio_base64": audio_base64,
                "audio_format": result["audio_format"],
                "latency_ms": result["latency_ms"],
                "request_id": result["request_id"],
                "text": alert_text
            }
        else:
            # Log error to audit
            await audit_service.log_action(
                action_type="audio_alert_failed",
                actor={"actor_id": "elevenlabs_service", "actor_type": "system", "role": "service"},
                description=f"Failed to generate audio alert for incident {incident_id}",
                resource_id=incident_id,
                resource_type="incident",
                metadata={
                    "error": result.get("error"),
                    "latency_ms": result.get("latency_ms")
                }
            )
            
            raise HTTPException(status_code=500, detail=result.get("error", "Audio generation failed"))
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/audio/{incident_id}")
async def get_alert_audio(incident_id: str):
    """
    Get audio alert for an incident (generates if not exists)
    Returns audio file directly
    """
    try:
<<<<<<< HEAD
        # Check if audio file exists in cache
        from pathlib import Path
        audio_dir = Path("audio_cache")
        audio_path = audio_dir / f"{incident_id}.mp3"
        
        if audio_path.exists():
            # Return cached audio file
            with open(audio_path, "rb") as f:
                audio_data = f.read()
            return Response(
                content=audio_data,
                media_type="audio/mpeg",
                headers={
                    "Content-Disposition": f"inline; filename=alert_{incident_id}.mp3",
                    "Cache-Control": "public, max-age=3600"
                }
            )
        
        # Generate audio if not cached
=======
        # Get incident
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        incident = await mongodb_service.get_incident(incident_id)
        if not incident:
            raise HTTPException(status_code=404, detail="Incident not found")
        
        # Build alert text
        severity = incident.get("severity", "unknown").upper()
        title = incident.get("title", "Unknown incident")
        alert_text = f"Alert: {severity} severity incident. {title}. Immediate attention required."
        
        # Generate audio
        result = await elevenlabs_service.text_to_speech(alert_text)
        
        if result["status"] in ["success", "mock"]:
<<<<<<< HEAD
            # Cache the audio file
            audio_dir.mkdir(exist_ok=True)
            with open(audio_path, "wb") as f:
                f.write(result["audio_data"])
            
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            # Return audio file directly
            return Response(
                content=result["audio_data"],
                media_type=result["audio_format"],
                headers={
                    "Content-Disposition": f"inline; filename=alert_{incident_id}.mp3",
                    "X-Request-ID": result["request_id"],
<<<<<<< HEAD
                    "X-Latency-MS": str(result["latency_ms"]),
                    "Cache-Control": "public, max-age=3600"
=======
                    "X-Latency-MS": str(result["latency_ms"])
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                }
            )
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "Audio generation failed"))
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
<<<<<<< HEAD


@router.get("/play/{incident_id}")
async def play_incident_audio(incident_id: str):
    """
    Play audio for an incident (serves cached or generates)
    This endpoint is used for real-time audio announcements
    """
    return await get_alert_audio(incident_id)
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
