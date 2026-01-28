"""
Background Audio Generation Service
Continuously monitors incidents and automatically generates ElevenLabs audio
"""
import asyncio
from pathlib import Path
from typing import Dict, Any, Set, Optional, Optional
from datetime import datetime, timezone
from core.logging import logger
from services.mongodb_service import MongoDBService
from services.change_stream_service import ChangeStreamService
from core.repositories.factory import get_incident_repository


class AudioGenerationService:
    """Background service that continuously generates audio for incidents"""
    
    def __init__(self, mongodb_service: MongoDBService, change_stream_service: Optional[ChangeStreamService] = None):
        self.mongodb_service = mongodb_service
        self.change_stream_service = change_stream_service
        self.running = False
        self._monitor_task: asyncio.Task = None
        self._change_stream_task: asyncio.Task = None
        self._processed_incidents: Set[str] = set()  # Track incidents we've processed
        self._check_interval = 5.0  # Check every 5 seconds
        self._audio_cache_dir = Path("audio_cache")
        self._audio_cache_dir.mkdir(exist_ok=True)
    
    async def start(self):
        """Start the background audio generation service"""
        if self.running:
            logger.warning("Audio generation service already running")
            return
        
        self.running = True
        
        # Start monitoring loop (polls for incidents without audio)
        self._monitor_task = asyncio.create_task(self._monitor_loop())
        
        # Start change stream listener (reacts immediately to new incidents)
        if self.change_stream_service:
            self._change_stream_task = asyncio.create_task(self._change_stream_loop())
        
        logger.info("Audio generation service: started (continuous mode)")
    
    async def stop(self):
        """Stop the background audio generation service"""
        self.running = False
        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass
        if self._change_stream_task:
            self._change_stream_task.cancel()
            try:
                await self._change_stream_task
            except asyncio.CancelledError:
                pass
        logger.info("Audio generation service: stopped")
    
    async def _monitor_loop(self):
        """Main monitoring loop - continuously checks for incidents without audio"""
        while self.running:
            try:
                await self._process_pending_incidents()
                await asyncio.sleep(self._check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Audio generation service error: {e}", exc_info=True)
                await asyncio.sleep(self._check_interval)
    
    async def _change_stream_loop(self):
        """Listen to change stream events for immediate audio generation"""
        if not self.change_stream_service:
            return
        
        try:
            async for event in self.change_stream_service.watch_incidents():
                if not self.running:
                    break
                
                # Only process new incidents
                if event.get("event_type") == "incidents_created":
                    incident_id = event.get("document_id")
                    incident_data = event.get("data", {})
                    
                    if incident_id and incident_id not in self._processed_incidents:
                        # Check if audio already exists
                        audio_path = self._audio_cache_dir / f"{incident_id}.mp3"
                        if not audio_path.exists():
                            # Generate audio immediately
                            await self._generate_audio_for_incident(incident_id, incident_data)
                            self._processed_incidents.add(incident_id)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Change stream listener error: {e}", exc_info=True)
    
    async def _change_stream_loop(self):
        """Listen to change stream events for immediate audio generation"""
        if not self.change_stream_service:
            return
        
        try:
            async for event in self.change_stream_service.watch_incidents():
                if not self.running:
                    break
                
                # Only process new incidents
                if event.get("event_type") == "incidents_created":
                    incident_id = event.get("document_id")
                    incident_data = event.get("data", {})
                    
                    if incident_id and incident_id not in self._processed_incidents:
                        # Check if audio already exists
                        audio_path = self._audio_cache_dir / f"{incident_id}.mp3"
                        if not audio_path.exists():
                            # Generate audio immediately
                            await self._generate_audio_for_incident(incident_id, incident_data)
                            self._processed_incidents.add(incident_id)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Change stream listener error: {e}", exc_info=True)
    
    async def _process_pending_incidents(self):
        """Process incidents that don't have audio yet"""
        try:
            # Get incident repository
            repo = get_incident_repository(self.mongodb_service)
            
            # Get all incidents (or recent ones) - fetch in batches
            all_incidents = []
            limit = 100
            skip = 0
            while True:
                batch, total = await repo.list(limit=limit, skip=skip)
                if not batch:
                    break
                all_incidents.extend(batch)
                if len(batch) < limit:
                    break
                skip += limit
            
            # Filter incidents that need audio
            incidents_to_process = []
            for incident in all_incidents:
                incident_id = incident.get("incident_id") or incident.get("_id")
                if not incident_id:
                    continue
                
                # Skip if already processed
                if incident_id in self._processed_incidents:
                    continue
                
                # Check if audio file already exists
                audio_path = self._audio_cache_dir / f"{incident_id}.mp3"
                if audio_path.exists():
                    self._processed_incidents.add(incident_id)
                    continue
                
                # Skip if incident is too old (optional - only process recent incidents)
                # Uncomment to only process incidents created in last 24 hours
                # created_at = incident.get("created_at")
                # if created_at:
                #     if isinstance(created_at, str):
                #         created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                #     age_hours = (datetime.now(timezone.utc) - created_at).total_seconds() / 3600
                #     if age_hours > 24:
                #         continue
                
                incidents_to_process.append(incident)
            
            # Process incidents (limit batch size to avoid overload)
            for incident in incidents_to_process[:10]:  # Process max 10 at a time
                incident_id = incident.get("incident_id") or incident.get("_id")
                if incident_id:
                    await self._generate_audio_for_incident(incident_id, incident)
                    self._processed_incidents.add(incident_id)
                    
        except Exception as e:
            logger.error(f"Error processing pending incidents: {e}", exc_info=True)
    
    async def _generate_audio_for_incident(self, incident_id: str, incident_data: Dict[str, Any]):
        """Generate audio for a specific incident"""
        try:
            from utils.audio_announcement import generate_incident_audio
            
            logger.info(f"Auto-generating audio for incident: {incident_id}")
            
            # Generate audio
            audio_info = await generate_incident_audio(incident_id, incident_data)
            
            if audio_info:
                logger.info(f"Audio generated successfully for incident: {incident_id}")
                
                # Broadcast via WebSocket if available
                try:
                    from routers.websocket import manager as ws_manager
                    if ws_manager:
                        broadcast_data = {
                            "event_type": "audio_generated",
                            "incident_id": incident_id,
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                            "audio": audio_info
                        }
                        await ws_manager.broadcast(broadcast_data)
                except Exception as ws_error:
                    logger.debug(f"Could not broadcast audio generation: {ws_error}")
            else:
                logger.warning(f"Audio generation returned None for incident: {incident_id}")
                
        except Exception as e:
            logger.error(f"Failed to generate audio for incident {incident_id}: {e}", exc_info=True)
    
    def mark_processed(self, incident_id: str):
        """Mark an incident as processed (useful for manual triggers)"""
        self._processed_incidents.add(incident_id)
    
    def clear_processed(self):
        """Clear processed incidents cache (useful for testing)"""
        self._processed_incidents.clear()
        logger.info("Cleared processed incidents cache")
