"""
WebSocket endpoint for real-time change streams
<<<<<<< HEAD
Production-stable with heartbeat and safe broadcasts
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Any, Optional, Set
from datetime import datetime, timezone
import json
import asyncio
from services.mongodb_service import MongoDBService
from services.change_stream_service import ChangeStreamService
from core.config import config
from core.metrics import metrics
from core.logging import logger
=======
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Any, Optional
from datetime import datetime
import json
import asyncio
from services.change_stream_service import ChangeStreamService
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

router = APIRouter()

# Global change stream service instance (will be initialized in main.py)
change_stream_service: Optional[ChangeStreamService] = None


<<<<<<< HEAD
class WebSocketManager:
    """Manages WebSocket connections with heartbeat and safe broadcasts"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self._broadcast_queue: asyncio.Queue = asyncio.Queue()
        self._broadcast_task: Optional[asyncio.Task] = None
        self._heartbeat_task: Optional[asyncio.Task] = None
        self._heartbeat_interval = 30.0
    
    @property
    def active_connections_count(self) -> int:
        """Get count of active connections"""
        return len(self.active_connections)
    
    async def connect(self, websocket: WebSocket, conn_id: str) -> str:
        """Add a new WebSocket connection"""
        await websocket.accept()
        self.active_connections[conn_id] = websocket
        metrics.set_ws_client_count(len(self.active_connections))
        logger.info(f"WebSocket connection added: {conn_id}", ws_clients=len(self.active_connections))
        return conn_id
    
    async def disconnect(self, websocket: WebSocket, conn_id: str):
        """Remove a WebSocket connection"""
        self.active_connections.pop(conn_id, None)
        metrics.set_ws_client_count(len(self.active_connections))
        logger.info(f"WebSocket connection removed: {conn_id}", ws_clients=len(self.active_connections))
    
    async def broadcast(self, message: Dict[str, Any]):
        """
        Broadcast message to all connected clients
        Safe: drops slow clients, non-blocking
        """
        if not self.active_connections:
            return
        
        # Add to queue for processing
        await self._broadcast_queue.put(message)
    
    async def _process_broadcast_queue(self):
        """Process broadcast queue with per-client timeout"""
        while True:
            try:
                # Wait for message with timeout
                try:
                    message = await asyncio.wait_for(
                        self._broadcast_queue.get(),
                        timeout=1.0
                    )
                except asyncio.TimeoutError:
                    continue
                
                # Broadcast to all connections with per-client timeout
                disconnected = []
                for conn_id, ws in list(self.active_connections.items()):
                    try:
                        await asyncio.wait_for(
                            ws.send_json(message),
                            timeout=0.5  # Drop slow clients
                        )
                    except (WebSocketDisconnect, asyncio.TimeoutError, Exception) as e:
                        logger.warning(f"WebSocket broadcast failed for {conn_id}: {e}")
                        disconnected.append(conn_id)
                
                # Remove disconnected
                for conn_id in disconnected:
                    await self.disconnect(None, conn_id)
                
                # Mark task as done
                self._broadcast_queue.task_done()
                
            except Exception as e:
                logger.error(f"Broadcast queue error: {e}")
                await asyncio.sleep(0.1)
    
    async def _heartbeat_loop(self):
        """Send periodic pings to keep connections alive"""
        while True:
            await asyncio.sleep(self._heartbeat_interval)
            if self.active_connections:
                await self.broadcast({
                    "type": "ping",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                })
    
    def start_broadcast_processor(self):
        """Start the broadcast processor and heartbeat tasks"""
        if self._broadcast_task is None or self._broadcast_task.done():
            self._broadcast_task = asyncio.create_task(self._process_broadcast_queue())
        if self._heartbeat_task is None or self._heartbeat_task.done():
            self._heartbeat_task = asyncio.create_task(self._heartbeat_loop())
    
    async def stop_broadcast_processor(self):
        """Stop the broadcast processor task"""
        if self._broadcast_task and not self._broadcast_task.done():
            self._broadcast_task.cancel()
            try:
                await self._broadcast_task
            except asyncio.CancelledError:
                pass
        if self._heartbeat_task and not self._heartbeat_task.done():
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass


# Global WebSocket manager instance
manager = WebSocketManager()


=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
def set_change_stream_service(service: ChangeStreamService):
    """Set the change stream service instance"""
    global change_stream_service
    change_stream_service = service
<<<<<<< HEAD
    # Don't start broadcast processor here - it will be started in lifespan
=======


def _serialize_value(val):
    """Helper to serialize datetime and other non-JSON types recursively."""
    if isinstance(val, datetime):
        return val.isoformat()
    if isinstance(val, dict):
        return {k: _serialize_value(v) for k, v in val.items()}
    if isinstance(val, list):
        return [_serialize_value(v) for v in val]
    if hasattr(val, "isoformat"):
        try:
            return val.isoformat()
        except Exception:
            return str(val)
    return val
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
<<<<<<< HEAD
    """
    WebSocket endpoint for real-time updates
    Works in MOCK/HYBRID/REAL modes
    """
    import uuid
    conn_id = str(uuid.uuid4())
    client_host = websocket.client.host if websocket.client else "unknown"
    
    try:
        await manager.connect(websocket, conn_id)
        logger.info(f"WebSocket connected: {conn_id}", client_host=client_host)
    except Exception as e:
        logger.error(f"Failed to accept WebSocket: {e}")
        return
    
    # Send welcome message
=======
    """WebSocket endpoint for change stream events."""
    client_host = websocket.client.host if websocket.client else "unknown"
    print(f"[*] WebSocket connection attempt from {client_host}")

    try:
        await websocket.accept()
        print(f"[OK] WebSocket connection accepted from {client_host}")
    except Exception as e:
        print(f"[ERROR] Failed to accept WebSocket connection: {e}")
        return

    # Initial connection message
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    try:
        await websocket.send_json({
            "event_type": "connection",
            "status": "connected",
<<<<<<< HEAD
            "mode": "polling" if (change_stream_service and change_stream_service.use_polling) else "change_streams",
            "message": "WebSocket connected"
        })
    except Exception as e:
        logger.warning(f"Failed to send welcome message: {e}")
        await manager.disconnect(None, conn_id)
        return
    
    # In MOCK mode or if change_stream_service not available, just keep connection alive
    if config.is_mock_mode() or not change_stream_service:
        try:
            while True:
                # Wait for messages or timeout
                try:
                    message = await asyncio.wait_for(
                        websocket.receive_text(),
                        timeout=30.0
                    )
                    try:
                        data = json.loads(message)
                        if data.get("type") == "ping":
                            await websocket.send_json({"type": "pong"})
                    except json.JSONDecodeError:
                        pass
                except asyncio.TimeoutError:
                    # Send ping to keep alive
                    await websocket.send_json({
                        "type": "ping",
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    })
        except WebSocketDisconnect:
            pass
        finally:
            await manager.disconnect(None, conn_id)
        return
    
    # REAL/HYBRID mode: watch change streams
    try:
        # Start watching if not already
        if not change_stream_service.watching:
            try:
                await asyncio.wait_for(
                    change_stream_service.start_watching(),
                    timeout=5.0
                )
            except asyncio.TimeoutError:
                logger.warning("Change stream startup timeout, using polling")
                change_stream_service.use_polling = True
                change_stream_service.watching = True
            except Exception as e:
                logger.warning(f"Change stream startup error: {e}")
                change_stream_service.use_polling = True
                change_stream_service.watching = True
        
        # Watch incidents and audit
        async def watch_incidents():
            try:
                async for event in change_stream_service.watch_incidents():
                    if event["event_type"] == "incidents_created":
                        await manager.broadcast({
                            "event_type": "incident_created",
                            "incident_id": event.get("document_id"),
                            "timestamp": event.get("timestamp"),
                            "data": event.get("data", {})
                        })
                    elif event["event_type"] == "incidents_updated":
                        await manager.broadcast({
                            "event_type": "incident_updated",
                            "incident_id": event.get("document_id"),
                            "timestamp": event.get("timestamp"),
                            "data": event.get("data", {})
                        })
            except Exception as e:
                logger.error(f"Error watching incidents: {e}")
        
        async def watch_audit():
            try:
                async for event in change_stream_service.watch_audit():
                    if event["event_type"] == "audit_created":
                        await manager.broadcast({
                            "event_type": "audit_created",
                            "audit_id": event.get("document_id"),
                            "timestamp": event.get("timestamp"),
                            "data": event.get("data", {})
                        })
            except Exception as e:
                logger.error(f"Error watching audit: {e}")
        
        # Handle incoming messages
=======
            "mode": "polling" if (change_stream_service and change_stream_service.use_polling) else "unknown",
            "message": "WebSocket connected"
        })
    except Exception as e:
        print(f"[WARN] Failed to send welcome message: {e}")

    # If change stream service isn't set, keep connection alive with pings
    if not change_stream_service:
        print("[WARN] WebSocket connected but change stream service not initialized")
        try:
            while True:
                await asyncio.sleep(30.0)
                await websocket.send_json({"type": "ping", "timestamp": datetime.utcnow().isoformat()})
        except WebSocketDisconnect:
            pass
        except Exception as e:
            print(f"WebSocket error: {e}")
        return

    # Ensure change stream service is started (may switch to polling)
    if not change_stream_service.watching:
        try:
            await asyncio.wait_for(change_stream_service.start_watching(), timeout=5.0)
        except asyncio.TimeoutError:
            print("[WARN] Change stream service startup timeout, using polling mode")
            change_stream_service.use_polling = True
            change_stream_service.watching = True
        except Exception as e:
            print(f"[WARN] Change stream service startup error: {e}")
            change_stream_service.use_polling = True
            change_stream_service.watching = True

    try:
        await websocket.send_json({
            "event_type": "connection",
            "status": "ready",
            "mode": "polling" if change_stream_service.use_polling else "change_streams",
            "message": "Subscribed to change streams"
        })

        async def watch_incidents():
            try:
                async for event in change_stream_service.watch_incidents():
                    if event.get("event_type") == "incidents_created":
                        await websocket.send_json({
                            "event_type": "incident_created",
                            "incident_id": event.get("document_id"),
                            "timestamp": _serialize_value(event.get("timestamp")),
                            "data": _serialize_value(event.get("data", {}))
                        })
                    elif event.get("event_type") == "incidents_updated":
                        await websocket.send_json({
                            "event_type": "incident_updated",
                            "incident_id": event.get("document_id"),
                            "timestamp": _serialize_value(event.get("timestamp")),
                            "data": _serialize_value(event.get("data", {}))
                        })
            except Exception as e:
                print(f"Error watching incidents: {e}")

        async def watch_audit():
            try:
                async for event in change_stream_service.watch_audit():
                    if event.get("event_type") == "audit_created":
                        await websocket.send_json({
                            "event_type": "audit_created",
                            "audit_id": event.get("document_id"),
                            "timestamp": _serialize_value(event.get("timestamp")),
                            "data": _serialize_value(event.get("data", {}))
                        })
            except Exception as e:
                print(f"Error watching audit: {e}")

        # Run watchers + message handler
        tasks = [
            asyncio.create_task(watch_incidents()),
            asyncio.create_task(watch_audit())
        ]

>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        async def handle_messages():
            try:
                while True:
                    try:
<<<<<<< HEAD
                        message = await asyncio.wait_for(
                            websocket.receive_text(),
                            timeout=30.0
                        )
=======
                        message = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                        try:
                            data = json.loads(message)
                            if data.get("type") == "ping":
                                await websocket.send_json({"type": "pong"})
                        except json.JSONDecodeError:
                            pass
                    except asyncio.TimeoutError:
<<<<<<< HEAD
                        # Keep connection alive - heartbeat handles this
                        pass
            except WebSocketDisconnect:
                pass
            except Exception as e:
                logger.error(f"Error in handle_messages: {e}")
        
        # Run watchers and message handler
        tasks = [
            asyncio.create_task(watch_incidents()),
            asyncio.create_task(watch_audit()),
            asyncio.create_task(handle_messages())
        ]
        
        # Wait for any task to complete or fail
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        
        # Cancel remaining tasks
        for task in pending:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        await manager.disconnect(None, conn_id)
=======
                        await websocket.send_json({"type": "ping", "timestamp": datetime.utcnow().isoformat()})
            except WebSocketDisconnect:
                pass
            except Exception as e:
                print(f"Error in handle_messages: {e}")

        tasks.append(asyncio.create_task(handle_messages()))

        try:
            done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_EXCEPTION)
            for task in done:
                if task.exception() is None:
                    # Restart completed watcher tasks
                    if "watch_incidents" in str(task):
                        tasks.append(asyncio.create_task(watch_incidents()))
                    elif "watch_audit" in str(task):
                        tasks.append(asyncio.create_task(watch_audit()))
                else:
                    print(f"Task error: {task.exception()}")
        except Exception as e:
            print(f"WebSocket task error: {e}")

        try:
            await handle_messages()
        except Exception:
            pass

    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"WebSocket error: {e}")
        try:
            await websocket.send_json({"error": str(e)})
        except Exception:
            pass
    finally:
        try:
            await websocket.close()
        except Exception:
            pass
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

