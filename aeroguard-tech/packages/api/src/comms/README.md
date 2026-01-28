# ElevenLabs Dispatch Service

## Overview

This module provides voice dispatch and audio generation services using ElevenLabs API. It includes rate limiting, retry logic, and automatic decision log integration.

## Features

✅ **Audio Generation**: Convert text to speech
✅ **Dispatch Calls**: Place voice calls (mock or real)
✅ **Rate Limiting**: Protects against API limits
✅ **Automatic Retries**: Handles transient failures
✅ **Decision Logging**: Automatically writes decision log entries
✅ **Mock Mode**: Works without API key for development

## Files

### `elevenlabs.py`
Main service module with:
- `ElevenLabsService`: Service class
- `ElevenLabsError`: Custom exception
- `place_dispatch_call()`: Convenience function
- `generate_audio()`: Convenience function

## Usage

### Generate Audio

```python
from src.comms import generate_audio

# Generate audio from text
audio_bytes, metadata = await generate_audio(
    message="High priority incident detected.",
    voice_id="21m00Tcm4TlvDq8ikWAM",  # Optional
    model_id="eleven_monolingual_v1"  # Optional
)

# Save audio file
with open("output.mp3", "wb") as f:
    f.write(audio_bytes)
```

### Place Dispatch Call

```python
from src.comms import place_dispatch_call

# Place a call
result = await place_dispatch_call(
    to_phone="+1234567890",
    message="High priority incident detected. Requires immediate attention.",
    priority="high",
    incident_id="inc_001"  # Optional, for logging
)

print(f"Call ID: {result['call_id']}")
print(f"Status: {result['status']}")
```

### Using Service Directly

```python
from src.comms import ElevenLabsService

service = ElevenLabsService()
result = await service.place_dispatch_call(
    to_phone="+1234567890",
    message="Test message",
    priority="medium",
    incident_id="inc_001"
)

# Clean up
await service.close()
```

## API Reference

### `place_dispatch_call(to_phone, message, priority, incident_id, voice_id)`

Places a dispatch call and writes decision log entry.

**Parameters:**
- `to_phone` (str): Phone number in E.164 format (e.g., "+1234567890")
- `message` (str): Message to speak
- `priority` (str): Call priority - "low", "medium", "high", "urgent" (default: "medium")
- `incident_id` (str, optional): Incident ID for decision log
- `voice_id` (str, optional): ElevenLabs voice ID

**Returns:**
```python
{
    "call_id": "call_abc123",
    "status": "completed",
    "to_phone": "+1234567890",
    "message": "...",
    "priority": "high",
    "duration_seconds": 30.0,
    "transcript": "...",
    "timestamp": "2024-01-24T10:30:00Z",
    "mock": False
}
```

### `generate_audio(message, voice_id, model_id)`

Generates audio from text.

**Parameters:**
- `message` (str): Text to convert to speech
- `voice_id` (str, optional): Voice ID (default: "21m00Tcm4TlvDq8ikWAM")
- `model_id` (str, optional): Model ID (default: "eleven_monolingual_v1")

**Returns:**
Tuple of `(audio_bytes, metadata_dict)`

## Rate Limiting

The service enforces rate limits:
- **Per Minute**: 50 requests
- **Per Day**: 10,000 requests

If rate limit is exceeded, `ElevenLabsError` is raised with `retry_after` seconds.

## Retry Logic

Automatic retries with exponential backoff:
- **Max Retries**: 3
- **Base Delay**: 1 second
- **Backoff**: Exponential (1s, 2s, 4s)

## Decision Log Integration

When `incident_id` is provided, the service automatically writes a decision log entry with:
- `actionType`: "dispatch"
- `modelMeta`: Service metadata (call_id, priority)
- `details`: Call details (to_phone, message, transcript, call_result)

## Mock Mode

If `ELEVENLABS_API_KEY` is not set or `USE_MOCK_ELEVENLABS=true`:
- Audio generation returns mock audio bytes
- Dispatch calls return mock success responses
- All functionality works without API key
- Useful for development and testing

## Error Handling

All errors are wrapped in `ElevenLabsError`:
- Rate limiting errors include `retry_after`
- API errors include `status_code`
- Network errors are retried automatically

## Configuration

Uses configuration from `config.py`:
- `ELEVENLABS_API_KEY`: Your ElevenLabs API key
- `USE_MOCK_ELEVENLABS`: Enable mock mode (default: true)

## Testing

Run the test script:

```bash
cd packages/api
python src/comms/_test_elevenlabs.py
```

## Production Notes

### Real Call Implementation

The current implementation generates audio and simulates calls. For production:

1. **ElevenLabs Conversations API**: Use ElevenLabs Conversations API for real calls
2. **Phone Number Validation**: Validate E.164 format
3. **Call Status Webhooks**: Handle call status updates via webhooks
4. **Transcript Storage**: Store call transcripts in decision logs
5. **Error Recovery**: Implement retry logic for failed calls

### Example Production Implementation

```python
# In place_dispatch_call, after generating audio:
# 1. Upload audio to ElevenLabs
# 2. Create conversation
# 3. Place call via Conversations API
# 4. Poll for status or use webhooks
# 5. Retrieve transcript
# 6. Update decision log with real transcript
```

## Limitations

- Current implementation uses mock calls (generates audio but doesn't place real calls)
- Phone number validation is minimal
- No webhook support for call status updates
- Transcripts are simulated (would need call recording in production)

