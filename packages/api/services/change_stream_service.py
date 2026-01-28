"""
Change Stream Service - Watches MongoDB collections and streams changes
Falls back to polling if Change Streams unavailable
"""
import asyncio
from typing import Dict, Any, AsyncIterator, Optional, Callable
<<<<<<< HEAD
from datetime import datetime, timezone
=======
from datetime import datetime
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
from services.mongodb_service import MongoDBService

class ChangeStreamService:
    def __init__(self, mongodb_service: MongoDBService):
        self.mongodb = mongodb_service
        self.watching = False
        self.use_polling = False
        self.last_poll_times = {
<<<<<<< HEAD
            "incidents": datetime.now(timezone.utc),
            "audit": datetime.now(timezone.utc)
=======
            "incidents": datetime.utcnow(),
            "audit": datetime.utcnow()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        }
        self._poll_task = None
    
    async def start_watching(self):
        """Start watching collections"""
        if self.watching:
            return
        
        # Don't block if MongoDB is not available
        if not self.mongodb.use_mock and not self.mongodb.client:
            print("MongoDB not connected, using mock polling mode")
            self.mongodb.use_mock = True
        
        self.watching = True
        
        # Try Change Streams first
        if not self.mongodb.use_mock:
            try:
<<<<<<< HEAD
                # Check if db is available before testing
                if self.mongodb.db is None:
                    raise Exception("MongoDB db is None")
                
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                # Test if change streams work by creating a watch cursor
                # Just test if the method exists and can be called
                test_collection = self.mongodb.db["incidents"]
                # Create watch cursor - if this fails, change streams aren't available
                # Add timeout to prevent hanging
                import asyncio
                test_stream = test_collection.watch([], max_await_time_ms=100)
                # Test with timeout
                await asyncio.wait_for(
                    test_collection.find_one(),
                    timeout=2.0
                )
                # If we get here, change streams are available
                # The stream will be garbage collected
                self.use_polling = False
                print("Using MongoDB Change Streams")
            except (asyncio.TimeoutError, Exception) as e:
                print(f"Change Streams not available, using polling: {e}")
                self.use_polling = True
                # If MongoDB is hanging, force mock mode
<<<<<<< HEAD
                if isinstance(e, asyncio.TimeoutError) or "None" in str(e):
                    print("MongoDB timeout or None detected, forcing mock mode")
=======
                if isinstance(e, asyncio.TimeoutError):
                    print("MongoDB timeout detected, forcing mock mode")
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                    self.mongodb.use_mock = True
        else:
            # Mock mode always uses polling
            self.use_polling = True
            print("Mock mode: using polling")
        
        if self.use_polling:
            # Start polling task
            self._poll_task = asyncio.create_task(self._poll_loop())
    
    async def stop_watching(self):
        """Stop watching collections"""
        self.watching = False
        if self._poll_task:
            self._poll_task.cancel()
            try:
                await self._poll_task
            except asyncio.CancelledError:
                pass
    
    async def watch_incidents(self) -> AsyncIterator[Dict[str, Any]]:
        """Watch incidents collection for changes"""
        if self.use_polling:
            async for event in self._poll_collection("incidents"):
                yield event
        else:
            async for event in self._watch_change_stream("incidents"):
                yield event
    
    async def watch_audit(self) -> AsyncIterator[Dict[str, Any]]:
        """Watch audit collection for changes"""
        if self.use_polling:
            async for event in self._poll_collection("audit"):
                yield event
        else:
            async for event in self._watch_change_stream("audit"):
                yield event
    
    async def _watch_change_stream(self, collection_name: str) -> AsyncIterator[Dict[str, Any]]:
        """Watch collection using Change Streams"""
        try:
<<<<<<< HEAD
            # Check if db is available
            if self.mongodb.use_mock or self.mongodb.db is None:
                # Fallback to polling if in mock mode or db is None
                self.use_polling = True
                async for event in self._poll_collection(collection_name):
                    yield event
                return
            
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            collection = self.mongodb.db[collection_name]
            pipeline = [{"$match": {"operationType": {"$in": ["insert", "update", "replace"]}}}]
            change_stream = collection.watch(
                pipeline,
                full_document="updateLookup"
            )
            
            async for change in change_stream:
                if not self.watching:
                    break
                event = self._format_change_event(change, collection_name)
                if event:
                    yield event
        except Exception as e:
            print(f"Change stream error for {collection_name}, switching to polling: {e}")
            self.use_polling = True
            async for event in self._poll_collection(collection_name):
                yield event
    
    async def _poll_collection(self, collection_name: str) -> AsyncIterator[Dict[str, Any]]:
        """Poll collection for changes (fallback)"""
<<<<<<< HEAD
        last_time = self.last_poll_times.get(collection_name, datetime.now(timezone.utc))
=======
        last_time = self.last_poll_times.get(collection_name, datetime.utcnow())
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
        while self.watching:
            try:
                # Get new/updated documents since last poll
                if collection_name == "incidents":
                    query = {
                        "$or": [
                            {"created_at": {"$gt": last_time}},
                            {"updated_at": {"$gt": last_time}},
                            {"_id": {"$exists": True}}  # For mock mode
                        ]
                    }
                else:  # audit
                    query = {
                        "$or": [
                            {"timestamp": {"$gt": last_time}},
                            {"_id": {"$exists": True}}  # For mock mode
                        ]
                    }
                
                if self.mongodb.use_mock:
                    # Mock polling
                    collection_data = self.mongodb._mock_data.get(collection_name, [])
                    for doc in collection_data:
                        doc_time = doc.get("created_at") or doc.get("timestamp") or doc.get("updated_at")
                        # Normalize doc_time to datetime if it's a string
                        if doc_time:
                            if isinstance(doc_time, str):
                                try:
                                    doc_time = datetime.fromisoformat(doc_time.replace('Z', '+00:00'))
                                except (ValueError, AttributeError):
                                    # If parsing fails, skip this doc
                                    continue
                            # Compare datetime objects
                            if isinstance(doc_time, datetime) and doc_time > last_time:
                                event = self._format_poll_event("insert", doc, collection_name)
                                if event:
                                    yield event
                else:
<<<<<<< HEAD
                    if self.mongodb.db is None:
                        # If db is None, skip database query
                        await asyncio.sleep(2)
                        continue
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                    collection = self.mongodb.db[collection_name]
                    cursor = collection.find(query).sort("_id", -1).limit(10)
                    docs = await cursor.to_list(length=10)
                    
                    for doc in docs:
                        event = self._format_poll_event("insert", doc, collection_name)
                        if event:
                            yield event
                
                # Update last poll time
<<<<<<< HEAD
                self.last_poll_times[collection_name] = datetime.now(timezone.utc)
=======
                self.last_poll_times[collection_name] = datetime.utcnow()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                
                # Wait before next poll
                await asyncio.sleep(2)  # Poll every 2 seconds
                
            except Exception as e:
                print(f"Polling error for {collection_name}: {e}")
                await asyncio.sleep(5)  # Wait longer on error
    
    async def _poll_loop(self):
        """Background polling loop"""
        while self.watching:
            await asyncio.sleep(1)
    
    def _format_change_event(self, change: Dict[str, Any], collection_name: str) -> Optional[Dict[str, Any]]:
        """Format MongoDB change event to our event format"""
        operation_type = change.get("operationType")
        
        if operation_type == "insert":
            event_type = f"{collection_name}_created"
        elif operation_type == "update":
            event_type = f"{collection_name}_updated"
        elif operation_type == "replace":
            event_type = f"{collection_name}_updated"
        else:
            return None
        
        document = change.get("fullDocument") or change.get("documentKey", {})
        doc_id = document.get("_id") or document.get("incident_id") or document.get("audit_id")
        
        return {
            "event_type": event_type,
            "collection": collection_name,
            "document_id": str(doc_id) if doc_id else None,
            "operation": operation_type,
<<<<<<< HEAD
            "timestamp": datetime.now(timezone.utc).isoformat(),
=======
            "timestamp": datetime.utcnow().isoformat(),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            "data": document
        }
    
    def _format_poll_event(self, operation: str, document: Dict[str, Any], collection_name: str) -> Optional[Dict[str, Any]]:
        """Format polled document to event format"""
        if operation == "insert":
            event_type = f"{collection_name}_created"
        elif operation == "update":
            event_type = f"{collection_name}_updated"
        else:
            return None
        
        doc_id = document.get("_id") or document.get("incident_id") or document.get("audit_id")
        
        return {
            "event_type": event_type,
            "collection": collection_name,
            "document_id": str(doc_id) if doc_id else None,
            "operation": operation,
<<<<<<< HEAD
            "timestamp": datetime.now(timezone.utc).isoformat(),
=======
            "timestamp": datetime.utcnow().isoformat(),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            "data": document
        }

