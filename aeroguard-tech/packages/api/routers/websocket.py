"""
WebSocket endpoint for real-time change streams
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Any, Optional
from datetime import datetime
import json
import asyncio
from services.change_stream_service import ChangeStreamService

router = APIRouter()

# Global change stream service instance (will be initialized in main.py)
change_stream_service: Optional[ChangeStreamService] = None


def set_change_stream_service(service: ChangeStreamService):
    """Set the change stream service instance"""
    global change_stream_service
    change_stream_service = service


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


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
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
    try:
        await websocket.send_json({
            "event_type": "connection",
            "status": "connected",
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

        async def handle_messages():
            try:
                while True:
                    try:
                        message = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                        try:
                            data = json.loads(message)
                            if data.get("type") == "ping":
                                await websocket.send_json({"type": "pong"})
                        except json.JSONDecodeError:
                            pass
                    except asyncio.TimeoutError:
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

