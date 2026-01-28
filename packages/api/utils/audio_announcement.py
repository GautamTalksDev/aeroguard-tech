"""
Helper function to generate audio announcement for incidents
Used by incidents, triage, and seed routers
"""
import asyncio
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime, timezone
from core.logging import logger


async def generate_incident_audio(incident_id: str, incident_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Generate audio announcement for an incident
    
    Returns:
        Dict with "url" and "text" keys if successful, None if failed
    """
    try:
        from services.elevenlabs_service import ElevenLabsService
        elevenlabs_service = ElevenLabsService()
        
        # Build announcement text
        severity = incident_data.get("severity", "unknown").upper()
        title = incident_data.get("title", "Unknown incident")
        priority_score = incident_data.get("priority_score", 0)
        priority_text = "critical" if priority_score >= 80 else "high" if priority_score >= 50 else "medium"
        
        audio_text = f"New {priority_text} priority incident. {severity} severity. {title}."
        
        # Generate audio (non-blocking - don't fail if audio generation fails)
        try:
            audio_result = await asyncio.wait_for(
                elevenlabs_service.text_to_speech(audio_text),
                timeout=5.0
            )
            
            if audio_result.get("status") in ["success", "mock"]:
                # Create audio directory if it doesn't exist
                audio_dir = Path("audio_cache")
                audio_dir.mkdir(exist_ok=True)
                
                # Save audio file
                audio_filename = f"{incident_id}.mp3"
                audio_path = audio_dir / audio_filename
                with open(audio_path, "wb") as f:
                    f.write(audio_result["audio_data"])
                
                # Return audio info
                return {
                    "url": f"/api/v1/audio/play/{incident_id}",
                    "text": audio_text,
                    "auto_play": True
                }
        except Exception as audio_error:
            logger.warning(f"Audio generation failed for incident {incident_id}: {audio_error}")
    except Exception as e:
        logger.warning(f"ElevenLabs service unavailable: {e}")
    
    return None
