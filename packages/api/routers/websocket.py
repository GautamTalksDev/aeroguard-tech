"""
WebSocket endpoint for real-time change streams
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Any, Optional
from datetime import datetime
import json
import asyncio
from services.mongodb_service import MongoDBService
from services.change_stream_service import ChangeStreamService

router = APIRouter()

# Global change stream service instance (will be initialized in main.py)
change_stream_service: Optional[ChangeStreamService] = None


def set_change_stream_service(service: ChangeStreamService):
    """Set the change stream service instance"""
    global change_stream_service
    change_stream_service = service


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time change streams
    Streams: incident_created, incident_updated, audit_created
    """
    client_host = websocket.client.host if websocket.client else "unknown"
    print(f"[*] WebSocket connection attempt from {client_host}")
    
    try:
        await websocket.accept()
        print(f"[OK] WebSocket connection accepted from {client_host}")
    except Exception as e:
        print(f"[ERROR] Failed to accept WebSocket connection: {e}")
        return
    
    # Send welcome message immediately to confirm connection
    try:
        await websocket.send_json({
            "event_type": "connection",
            "status": "connected",
            "mode": "polling" if (change_stream_service and change_stream_service.use_polling) else "unknown",
            "message": "WebSocket connected"
        })
    except Exception as e:
        print(f"[WARN] Failed to send welcome message: {e}")
        # Don't return - keep connection open
    
    if not change_stream_service:
        # Service not initialized - keep connection open but in limited mode
        print("[WARN] WebSocket connected but change stream service not initialized")
        # Keep connection alive with periodic pings
        try:
            while True:
                await asyncio.sleep(30.0)
                await websocket.send_json({
                    "type": "ping",
                    "timestamp": str(datetime.utcnow())
                })
        except WebSocketDisconnect:
            pass
        except Exception as e:
            print(f"WebSocket error: {e}")
        return
    
    # Start watching if not already (with timeout to prevent hanging)
    if not change_stream_service.watching:
        try:
            await asyncio.wait_for(
                change_stream_service.start_watching(),
                timeout=5.0
            )
        except asyncio.TimeoutError:
            print("[WARN] Change stream service startup timeout, using polling mode")
            change_stream_service.use_polling = True
            change_stream_service.watching = True
        except Exception as e:
            print(f"[WARN] Change stream service startup error: {e}")
            change_stream_service.use_polling = True
            change_stream_service.watching = True
    
    try:
        # Send updated welcome message with mode info (only if service is ready)
        await websocket.send_json({
            "event_type": "connection",
            "status": "ready",
            "mode": "polling" if change_stream_service.use_polling else "change_streams",
            "message": "Subscribed to change streams"
        })
        
        # Create tasks for watching both collections
        
        async def watch_incidents():
            try:
                async for event in change_stream_service.watch_incidents():
                    # Map to expected event types
                    if event["event_type"] == "incidents_created":
                        await websocket.send_json({
                            "event_type": "incident_created",
                            "incident_id": event.get("document_id"),
                            "timestamp": event.get("timestamp"),
                            "data": event.get("data", {})
                        })
                    elif event["event_type"] == "incidents_updated":
                        await websocket.send_json({
                            "event_type": "incident_updated",
                            "incident_id": event.get("document_id"),
                            "timestamp": event.get("timestamp"),
                            "data": event.get("data", {})
                        })
            except Exception as e:
                print(f"Error watching incidents: {e}")
        
        async def watch_audit():
            try:
                async for event in change_stream_service.watch_audit():
                    if event["event_type"] == "audit_created":
                        await websocket.send_json({
                            "event_type": "audit_created",
                            "audit_id": event.get("document_id"),
                            "timestamp": event.get("timestamp"),
                            "data": event.get("data", {})
                        })
            except Exception as e:
                print(f"Error watching audit: {e}")
        
        # Run both watchers concurrently
        tasks = [
            asyncio.create_task(watch_incidents()),
            asyncio.create_task(watch_audit())
        ]
        
        # Also handle incoming messages (for ping/pong and keep connection alive)
        async def handle_messages():
            try:
                while True:
                    try:
                        message = await asyncio.wait_for(
                            websocket.receive_text(),
                            timeout=30.0  # Timeout to check if connection is still alive
                        )
                        try:
                            data = json.loads(message)
                            if data.get("type") == "ping":
                                await websocket.send_json({"type": "pong"})
                        except json.JSONDecodeError:
                            pass
                    except asyncio.TimeoutError:
                        # Send ping to keep connection alive
                        await websocket.send_json({"type": "ping", "timestamp": str(datetime.utcnow())})
            except WebSocketDisconnect:
                pass
            except Exception as e:
                print(f"Error in handle_messages: {e}")
        
        tasks.append(asyncio.create_task(handle_messages()))
        
        # Keep connection alive - wait for disconnect
        # If watchers complete, just keep the message handler running
        try:
            # Wait for any task to fail or disconnect
            done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_EXCEPTION)
            # If a task completed normally, restart it
            for task in done:
                if task.exception() is None:
                    # Task completed normally, restart it
                    if "watch_incidents" in str(task):
                        tasks.append(asyncio.create_task(watch_incidents()))
                    elif "watch_audit" in str(task):
                        tasks.append(asyncio.create_task(watch_audit()))
                else:
                    print(f"Task error: {task.exception()}")
        except Exception as e:
            print(f"WebSocket task error: {e}")
        
        # Keep message handler running to maintain connection
        try:
            await handle_messages()
        except:
            pass
        
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"WebSocket error: {e}")
        await websocket.send_json({
            "error": str(e)
        })
    finally:
        await websocket.close()

