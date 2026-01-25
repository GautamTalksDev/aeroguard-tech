"""
Communication Services
Provides voice dispatch and audio generation via ElevenLabs
"""
from .elevenlabs import (
    ElevenLabsService,
    ElevenLabsError,
    get_elevenlabs_service,
    place_dispatch_call,
    generate_audio
)

__all__ = [
    'ElevenLabsService',
    'ElevenLabsError',
    'get_elevenlabs_service',
    'place_dispatch_call',
    'generate_audio'
]

