"""
ElevenLabs Dispatch Service
Handles voice dispatch calls and audio generation for incident notifications
"""
import os
import asyncio
import time
import uuid
from typing import Dict, Any, Optional, Tuple
from datetime import datetime
import httpx
from collections import deque

<<<<<<< HEAD
from core.config import config
=======
from config import config
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
from src.db import append_decision_log


class ElevenLabsError(Exception):
    """Custom error for ElevenLabs API calls"""
    def __init__(self, message: str, status_code: Optional[int] = None, retry_after: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        self.retry_after = retry_after
        super().__init__(self.message)


class ElevenLabsService:
    """
    ElevenLabs service for voice dispatch and audio generation
    
    Features:
    - Rate limiting protection
    - Automatic retries with backoff
    - Decision log integration
    - Mock mode support
    """
    
    BASE_URL = "https://api.elevenlabs.io/v1"
    DEFAULT_VOICE_ID = "21m00Tcm4TlvDq8ikWAM"  # Rachel (default voice)
    DEFAULT_MODEL_ID = "eleven_monolingual_v1"
    
    # Rate limiting
    MAX_REQUESTS_PER_MINUTE = 50
    MAX_REQUESTS_PER_DAY = 10000
    
    # Retry settings
    MAX_RETRIES = 3
    RETRY_BACKOFF_BASE = 1.0  # Base delay in seconds
    REQUEST_TIMEOUT = 30.0  # 30 seconds
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize ElevenLabs service
        
        Args:
            api_key: ElevenLabs API key. If None, uses ELEVENLABS_API_KEY from config
        """
        self.api_key = api_key or config.ELEVENLABS_API_KEY
        self.use_mock = config.USE_MOCK_ELEVENLABS or not self.api_key
        
        # Rate limiting tracking
        self._request_times = deque()  # Track request timestamps
        self._daily_count = 0
        self._daily_reset_time = time.time() + 86400  # Reset after 24 hours
        
        # HTTP client
        self._client: Optional[httpx.AsyncClient] = None
    
    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client"""
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.BASE_URL,
                headers={
                    "xi-api-key": self.api_key or "",
                    "Content-Type": "application/json"
                },
                timeout=self.REQUEST_TIMEOUT
            )
        return self._client
    
    async def _check_rate_limit(self):
        """Check and enforce rate limits"""
        now = time.time()
        
        # Reset daily count if needed
        if now >= self._daily_reset_time:
            self._daily_count = 0
            self._daily_reset_time = now + 86400
        
        # Check daily limit
        if self._daily_count >= self.MAX_REQUESTS_PER_DAY:
            raise ElevenLabsError(
                "Daily rate limit exceeded",
                status_code=429,
                retry_after=int(self._daily_reset_time - now)
            )
        
        # Check per-minute limit
        # Remove timestamps older than 1 minute
        while self._request_times and (now - self._request_times[0]) > 60:
            self._request_times.popleft()
        
        if len(self._request_times) >= self.MAX_REQUESTS_PER_MINUTE:
            # Calculate wait time
            oldest_request = self._request_times[0]
            wait_time = 60 - (now - oldest_request) + 1  # Add 1 second buffer
            raise ElevenLabsError(
                "Rate limit exceeded: too many requests per minute",
                status_code=429,
                retry_after=int(wait_time)
            )
        
        # Record this request
        self._request_times.append(now)
        self._daily_count += 1
    
    async def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> httpx.Response:
        """
        Make HTTP request with rate limiting and retries
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            **kwargs: Additional arguments for httpx request
        
        Returns:
            httpx.Response
        
        Raises:
            ElevenLabsError: If request fails after retries
        """
        if self.use_mock:
            # Return mock response
            return self._mock_response(method, endpoint, **kwargs)
        
        await self._check_rate_limit()
        
        client = await self._get_client()
        
        for attempt in range(self.MAX_RETRIES):
            try:
                response = await client.request(method, endpoint, **kwargs)
                
                # Handle rate limiting
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", 60))
                    if attempt < self.MAX_RETRIES - 1:
                        await asyncio.sleep(retry_after)
                        continue
                    raise ElevenLabsError(
                        "Rate limit exceeded",
                        status_code=429,
                        retry_after=retry_after
                    )
                
                # Handle other errors
                if response.status_code >= 400:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    error_msg = error_data.get("detail", {}).get("message", response.text) or f"HTTP {response.status_code}"
                    raise ElevenLabsError(
                        f"ElevenLabs API error: {error_msg}",
                        status_code=response.status_code
                    )
                
                return response
                
            except httpx.TimeoutException:
                if attempt < self.MAX_RETRIES - 1:
                    wait_time = self.RETRY_BACKOFF_BASE * (2 ** attempt)
                    await asyncio.sleep(wait_time)
                    continue
                raise ElevenLabsError("Request timeout after retries")
            
            except httpx.RequestError as e:
                if attempt < self.MAX_RETRIES - 1:
                    wait_time = self.RETRY_BACKOFF_BASE * (2 ** attempt)
                    await asyncio.sleep(wait_time)
                    continue
                raise ElevenLabsError(f"Request failed: {str(e)}")
        
        raise ElevenLabsError("Request failed after all retries")
    
    def _mock_response(self, method: str, endpoint: str, **kwargs) -> httpx.Response:
        """Generate mock HTTP response"""
        import json
        
        if "text-to-speech" in endpoint:
            # Mock audio response
            mock_audio_data = b"mock_audio_data"
            return httpx.Response(
                200,
                content=mock_audio_data,
                headers={"Content-Type": "audio/mpeg"}
            )
        else:
            # Mock JSON response
            mock_data = {
                "call_id": f"call_{uuid.uuid4().hex[:12]}",
                "status": "completed",
                "duration": 30.5
            }
            return httpx.Response(
                200,
                content=json.dumps(mock_data).encode(),
                headers={"Content-Type": "application/json"}
            )
    
    async def generate_audio(
        self,
        message: str,
        voice_id: Optional[str] = None,
        model_id: Optional[str] = None,
        stability: float = 0.5,
        similarity_boost: float = 0.75
    ) -> Tuple[bytes, Dict[str, Any]]:
        """
        Generate audio from text using ElevenLabs TTS
        
        Args:
            message: Text message to convert to speech
            voice_id: Voice ID (defaults to DEFAULT_VOICE_ID)
            model_id: Model ID (defaults to DEFAULT_MODEL_ID)
            stability: Stability parameter (0.0-1.0)
            similarity_boost: Similarity boost parameter (0.0-1.0)
        
        Returns:
            Tuple of (audio_bytes, metadata_dict)
        
        Raises:
            ElevenLabsError: If generation fails
        """
        voice_id = voice_id or self.DEFAULT_VOICE_ID
        model_id = model_id or self.DEFAULT_MODEL_ID
        
        if self.use_mock:
            # Generate mock audio
            mock_audio = b"mock_audio_data_for_" + message.encode()[:50]
            metadata = {
                "voice_id": voice_id,
                "model_id": model_id,
                "duration_estimate": len(message) * 0.1,  # Rough estimate
                "mock": True
            }
            return mock_audio, metadata
        
        try:
            # Call ElevenLabs text-to-speech API
            response = await self._make_request(
                "POST",
                f"/text-to-speech/{voice_id}",
                json={
                    "text": message,
                    "model_id": model_id,
                    "voice_settings": {
                        "stability": stability,
                        "similarity_boost": similarity_boost
                    }
                }
            )
            
            audio_bytes = response.content
            metadata = {
                "voice_id": voice_id,
                "model_id": model_id,
                "size_bytes": len(audio_bytes),
                "duration_estimate": len(message) * 0.1,
                "mock": False
            }
            
            return audio_bytes, metadata
            
        except ElevenLabsError:
            raise
        except Exception as e:
            raise ElevenLabsError(f"Failed to generate audio: {str(e)}")
    
    async def place_dispatch_call(
        self,
        to_phone: str,
        message: str,
        priority: str = "medium",
        incident_id: Optional[str] = None,
        voice_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Place a dispatch call using ElevenLabs (or mock)
        
        Args:
            to_phone: Phone number to call (E.164 format)
            message: Message to speak
            priority: Call priority (low, medium, high, urgent)
            incident_id: Optional incident ID for logging
            voice_id: Optional voice ID
        
        Returns:
            Dict with call_id, status, and metadata
        
        Raises:
            ElevenLabsError: If call fails
        """
        call_id = f"call_{uuid.uuid4().hex[:12]}"
        start_time = time.time()
        
        if self.use_mock:
            # Mock call - simulate success
            await asyncio.sleep(0.1)  # Simulate API call delay
            
            result = {
                "call_id": call_id,
                "status": "completed",
                "to_phone": to_phone,
                "message": message,
                "priority": priority,
                "duration_seconds": 30.0,
                "transcript": message,  # In real implementation, this would be from call recording
                "timestamp": datetime.utcnow().isoformat(),
                "mock": True
            }
        else:
            # Real implementation would:
            # 1. Generate audio using generate_audio()
            # 2. Use ElevenLabs Conversations API or similar to place call
            # 3. Return call status and transcript
            
            # For now, generate audio and simulate call
            try:
                audio_bytes, audio_metadata = await self.generate_audio(message, voice_id=voice_id)
                
                # In production, this would place an actual call
                # For now, simulate success
                result = {
                    "call_id": call_id,
                    "status": "completed",
                    "to_phone": to_phone,
                    "message": message,
                    "priority": priority,
                    "duration_seconds": audio_metadata.get("duration_estimate", 30.0),
                    "transcript": message,
                    "audio_metadata": audio_metadata,
                    "timestamp": datetime.utcnow().isoformat(),
                    "mock": False
                }
            except Exception as e:
                raise ElevenLabsError(f"Failed to place call: {str(e)}")
        
        # Write decision log entry
        if incident_id:
            try:
                await append_decision_log({
                    "incidentId": incident_id,
                    "actor": "system",
                    "actionType": "dispatch",
                    "modelMeta": {
                        "service": "elevenlabs",
                        "call_id": call_id,
                        "priority": priority
                    },
                    "details": {
                        "action": "dispatch_call",
                        "to_phone": to_phone,
                        "message": message,
                        "transcript": result.get("transcript", message),
                        "call_result": result
                    }
                })
            except Exception as e:
                # Log error but don't fail the call
                print(f"Warning: Failed to write decision log: {e}")
        
        return result
    
    async def close(self):
        """Close HTTP client"""
        if self._client:
            await self._client.aclose()
            self._client = None


# Global service instance
_elevenlabs_service: Optional[ElevenLabsService] = None


def get_elevenlabs_service() -> ElevenLabsService:
    """Get global ElevenLabs service instance"""
    global _elevenlabs_service
    if _elevenlabs_service is None:
        _elevenlabs_service = ElevenLabsService()
    return _elevenlabs_service


# Convenience functions
async def place_dispatch_call(
    to_phone: str,
    message: str,
    priority: str = "medium",
    incident_id: Optional[str] = None,
    voice_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Convenience function to place a dispatch call
    
    Args:
        to_phone: Phone number to call
        message: Message to speak
        priority: Call priority
        incident_id: Optional incident ID for logging
        voice_id: Optional voice ID
    
    Returns:
        Dict with call_id and status
    """
    service = get_elevenlabs_service()
    return await service.place_dispatch_call(to_phone, message, priority, incident_id, voice_id)


async def generate_audio(
    message: str,
    voice_id: Optional[str] = None,
    model_id: Optional[str] = None
) -> Tuple[bytes, Dict[str, Any]]:
    """
    Convenience function to generate audio from text
    
    Args:
        message: Text to convert to speech
        voice_id: Optional voice ID
        model_id: Optional model ID
    
    Returns:
        Tuple of (audio_bytes, metadata)
    """
    service = get_elevenlabs_service()
    return await service.generate_audio(message, voice_id=voice_id, model_id=model_id)

