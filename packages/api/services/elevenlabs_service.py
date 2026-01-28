"""
ElevenLabs Text-to-Speech Service
"""
import os
import httpx
from typing import Optional, Dict, Any
from datetime import datetime, timezone

class ElevenLabsService:
    def __init__(self):
        from core.config import config
        self.api_key = config.ELEVENLABS_API_KEY or ""
        self.use_mock = not config.should_use_real_elevenlabs()
        self.base_url = "https://api.elevenlabs.io/v1"
        # Default voice ID (Rachel - professional female voice)
        self.default_voice_id = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
        
    async def text_to_speech(
        self,
        text: str,
        voice_id: Optional[str] = None,
        model_id: str = "eleven_monolingual_v1"
    ) -> Dict[str, Any]:
        """
        Convert text to speech using ElevenLabs API
        Returns audio data and metadata
        """
        if self.use_mock:
            return await self._mock_text_to_speech(text)
        
        voice_id = voice_id or self.default_voice_id
        url = f"{self.base_url}/text-to-speech/{voice_id}"
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        payload = {
            "text": text,
            "model_id": model_id,
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }
        
        start_time = datetime.now(timezone.utc)
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                
                audio_data = response.content
                latency_ms = int((datetime.now(timezone.utc) - start_time).total_seconds() * 1000)
                
                # Get request ID from headers if available
                request_id = response.headers.get("request-id", f"mock_{datetime.now(timezone.utc).timestamp()}")
                
                return {
                    "audio_data": audio_data,
                    "audio_format": "audio/mpeg",
                    "latency_ms": latency_ms,
                    "request_id": request_id,
                    "voice_id": voice_id,
                    "model_id": model_id,
                    "text_length": len(text),
                    "status": "success"
                }
        except httpx.HTTPStatusError as e:
            return {
                "audio_data": None,
                "status": "error",
                "error": f"HTTP {e.response.status_code}: {e.response.text}",
                "latency_ms": int((datetime.now(timezone.utc) - start_time).total_seconds() * 1000)
            }
        except Exception as e:
            return {
                "audio_data": None,
                "status": "error",
                "error": str(e),
                "latency_ms": int((datetime.now(timezone.utc) - start_time).total_seconds() * 1000)
            }
    
    async def _mock_text_to_speech(self, text: str) -> Dict[str, Any]:
        """
        Mock TTS for development/testing
        Returns a minimal mock response
        """
        # Simulate processing time
        import asyncio
        await asyncio.sleep(0.1)
        
        return {
            "audio_data": b"MOCK_AUDIO_DATA",  # In real scenario, this would be actual audio bytes
            "audio_format": "audio/mpeg",
            "latency_ms": 100,
            "request_id": f"mock_{datetime.now(timezone.utc).timestamp()}",
            "voice_id": self.default_voice_id,
            "model_id": "mock_model",
            "text_length": len(text),
            "status": "mock"
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """Check if ElevenLabs service is available"""
        if self.use_mock:
            return {"status": "mock", "available": True}
        
        if not self.api_key:
            return {"status": "not_configured", "available": False}
        
        try:
            # Simple test with minimal text
            result = await self.text_to_speech("test", model_id="eleven_monolingual_v1")
            if result["status"] == "success":
                return {"status": "connected", "available": True}
            else:
                return {"status": "error", "available": False, "error": result.get("error")}
        except Exception as e:
            return {"status": "error", "available": False, "error": str(e)}
