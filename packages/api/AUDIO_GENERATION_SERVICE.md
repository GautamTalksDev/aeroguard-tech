# Continuous ElevenLabs Audio Generation Service

## Overview

A background service has been implemented that **continuously and automatically generates ElevenLabs audio** for all incidents without requiring manual triggers. The service runs 24/7 and processes incidents in real-time.

## Features

### 1. **Continuous Monitoring**
- Polls the database every 5 seconds for incidents without audio
- Processes incidents in batches (max 10 at a time to avoid overload)
- Automatically skips incidents that already have audio files

### 2. **Real-time Change Stream Listening**
- Listens to MongoDB change streams for immediate processing
- Generates audio immediately when new incidents are created
- Falls back to polling if change streams are unavailable

### 3. **Automatic Processing**
- No manual triggers required
- Runs continuously in the background
- Starts automatically when the server starts
- Stops gracefully when the server shuts down

### 4. **Smart Caching**
- Tracks processed incidents to avoid duplicate work
- Checks for existing audio files before generating
- Caches audio files in `packages/api/audio_cache/`

## How It Works

1. **Service Startup**: When the FastAPI server starts, the `AudioGenerationService` automatically starts in the background
2. **Dual Monitoring**:
   - **Change Stream Listener**: Reacts immediately to new incidents (if MongoDB change streams are available)
   - **Polling Loop**: Checks every 5 seconds for incidents without audio (fallback and catch-all)
3. **Audio Generation**: For each incident without audio:
   - Generates audio using ElevenLabs TTS
   - Saves audio file to cache
   - Broadcasts via WebSocket (if available)
   - Marks incident as processed

## Files Created/Modified

### New Files
- `packages/api/services/audio_generation_service.py` - Main service implementation

### Modified Files
- `packages/api/main.py` - Integrated the service into the application lifecycle

## Configuration

The service uses the same configuration as the rest of the application:
- **Mock Mode**: Uses mock ElevenLabs service (no API key needed)
- **Real Mode**: Uses real ElevenLabs API (requires `ELEVENLABS_API_KEY`)

## Logging

The service logs important events:
- `INFO`: Service started/stopped
- `INFO`: Audio generated successfully for incident
- `WARNING`: Audio generation returned None
- `ERROR`: Failed to generate audio (with full traceback)

## Testing

### Verify Service is Running

1. Start the server:
   ```bash
   npm run dev
   # or
   cd packages/api && python -m uvicorn main:app --reload
   ```

2. Check logs for:
   ```
   Audio generation service: started (continuous mode)
   ```

3. Create an incident (via API or seed):
   ```bash
   curl -X POST http://localhost:8000/api/v1/seed/incidents
   ```

4. Watch logs for:
   ```
   Auto-generating audio for incident: inc_xxxxx
   Audio generated successfully for incident: inc_xxxxx
   ```

5. Verify audio file exists:
   ```bash
   ls packages/api/audio_cache/
   ```

### Test Continuous Processing

1. Create multiple incidents without audio
2. Wait up to 5 seconds
3. Check `audio_cache/` directory - all incidents should have audio files
4. Check logs - should see multiple "Auto-generating audio" messages

## Performance

- **Check Interval**: 5 seconds (configurable via `_check_interval`)
- **Batch Size**: Max 10 incidents per cycle (prevents overload)
- **Non-blocking**: All operations are async and don't block the main server
- **Error Handling**: Errors are logged but don't stop the service

## Troubleshooting

### Service Not Starting
- Check logs for errors during startup
- Verify MongoDB service is initialized
- Check that change stream service is available (optional)

### Audio Not Generating
- Check ElevenLabs service configuration
- Verify API key is set (if using real mode)
- Check logs for specific error messages
- Verify incidents exist in the database

### Too Many Audio Files
- The service processes ALL incidents without audio
- To limit to recent incidents only, uncomment the age check in `_process_pending_incidents()`

## Future Enhancements

Possible improvements:
- Configurable check interval
- Priority-based processing (critical incidents first)
- Rate limiting for ElevenLabs API calls
- Retry logic for failed generations
- Metrics/statistics endpoint
