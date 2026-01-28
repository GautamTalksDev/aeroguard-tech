"""
MongoDB Service with Atlas Vector Search, Change Streams, TTL, and Time-Series Collections
"""
import os
import asyncio
from typing import Dict, List, Any, Optional, AsyncIterator
<<<<<<< HEAD
from datetime import datetime, timedelta, timezone
=======
from datetime import datetime, timedelta
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import CollectionInvalid, OperationFailure
import json

class MongoDBService:
<<<<<<< HEAD
    def __init__(self):
        # Load from core config module
        from core.config import config
        self.uri = config.MONGODB_URI or ""
        self.db_name = config.MONGODB_DB
        
        # Respect config mode and USE_REAL_MONGO flag
        self.use_mock = not config.should_use_real_mongo()
        
        self.client: Optional[AsyncIOMotorClient] = None
        self.db: Optional[AsyncIOMotorDatabase] = None
        
        # Mock data storage (always initialized, even if not used)
        self._mock_data = {
            "incidents": [],
            "decisions": [],
            "audit": [],
            "signals_ts": [],
            "decision_log": [],
            "decision_bundles": [],
            "signals": [],
            "time_series": [],
            "vector_embeddings": {}
        }
    
    async def connect(self):
        """Connect to MongoDB Atlas with optimized settings"""
        # Don't try to connect if in mock mode or URI is empty
        if self.use_mock or not self.uri or not self.uri.strip():
            print("ℹ️  MongoDB: Using mock mode (no connection attempted)")
            self.use_mock = True
            return
        
        # Validate URI format
        if not self.uri.startswith(("mongodb://", "mongodb+srv://")):
            print(f"⚠️  MongoDB: Invalid URI format, using mock mode")
            self.use_mock = True
            return
        
        try:
            # Optimized connection settings - FAIL FAST
            self.client = AsyncIOMotorClient(
                self.uri,
                serverSelectionTimeoutMS=5000,  # 5 seconds max for selection
                connectTimeoutMS=5000,      # 5 seconds max for connection
                socketTimeoutMS=5000,       # 5 seconds max for socket
                maxPoolSize=50,
                minPoolSize=1,              # Don't force min pool creation on startup
                maxIdleTimeMS=45000,
                retryWrites=True,
                retryReads=True,
                uuidRepresentation='standard'
            )
            # Try to ping with strict timeout - Raise exception if fails
            await asyncio.wait_for(
                self.client.admin.command('ping'),
                timeout=5.0
            )
            self.db = self.client[self.db_name]
            self.use_mock = False  # Successfully connected, disable mock
            print("✅ MongoDB Atlas connected successfully")
        except asyncio.TimeoutError:
            print("⚠️  MongoDB: Connection timeout, falling back to mock mode")
            self.use_mock = True
            if self.client:
                self.client.close()
                self.client = None
        except Exception as e:
            error_msg = str(e)
            if "Empty host" in error_msg or "extra comma" in error_msg:
                print(f"⚠️  MongoDB: Invalid URI format ({error_msg[:100]}), using mock mode")
            else:
                print(f"⚠️  MongoDB: Connection failed ({error_msg[:100]}), using mock mode")
            self.use_mock = True
            if self.client:
                try:
                    self.client.close()
                except:
                    pass
                self.client = None
            self.db = None
=======
    # Mock data storage - shared across instances for consistent demo/test state
    _mock_data = {
        "incidents": [],
        "decisions": [],
        "audit": [],
        "signals": [],
        "signals_ts": [],
        "decision_log": [],
        "time_series": [],
        "vector_embeddings": {}
    }

    def __init__(self):
        self.uri = os.getenv("MONGODB_URI", "")
        self.db_name = os.getenv("MONGODB_DB", "aeroguard")
        
        # Respect environment variable for mock mode
        self.use_mock = os.getenv("USE_MOCK_MONGODB", "false").lower() == "true"
        # If in DEMO mode and no URI is provided, default to mock
        if os.getenv("MODE", "DEMO") == "DEMO" and not self.uri:
            self.use_mock = True
            
        self.client: Optional[AsyncIOMotorClient] = None
        self.db: Optional[AsyncIOMotorDatabase] = None
        
        if self.use_mock:
            print("MongoDB Service: Initialized in MOCK mode")
    
    async def connect(self):
        """Connect to MongoDB Atlas with optimized settings"""
        if self.use_mock:
            print("MongoDB Service: Skipping real connection (MOCK mode active)")
            return
            
        # Optimized connection settings - FAIL FAST
        self.client = AsyncIOMotorClient(
            self.uri,
            serverSelectionTimeoutMS=5000,  # 5 seconds max for selection
            connectTimeoutMS=5000,      # 5 seconds max for connection
            socketTimeoutMS=5000,       # 5 seconds max for socket
            maxPoolSize=50,
            minPoolSize=1,              # Don't force min pool creation on startup
            maxIdleTimeMS=45000,
            retryWrites=True,
            retryReads=True,
            uuidRepresentation='standard'
        )
        # Try to ping with strict timeout - Raise exception if fails
        await asyncio.wait_for(
            self.client.admin.command('ping'),
            timeout=5.0
        )
        self.db = self.client[self.db_name]
        print("✅ MongoDB Atlas connected successfully")
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    
    async def disconnect(self):
        """Disconnect from MongoDB"""
        if self.client:
            self.client.close()
            self.client = None
    
    async def health_check(self) -> Dict[str, Any]:
        """Health check that never hangs"""
        if self.use_mock:
            return {"status": "mock", "available": True}
        
        if not self.client:
            return {"status": "not_connected", "available": False}
        
        try:
            # Strict 2s timeout for health check
            await asyncio.wait_for(
                self.client.admin.command('ping'),
                timeout=2.0
            )
            return {"status": "connected", "available": True}
        except asyncio.TimeoutError:
            return {"status": "timeout", "available": False, "error": "Connection timeout"}
        except Exception as e:
            return {"status": "error", "available": False, "error": str(e)}
    
    async def initialize_collections(self):
        """Initialize all required collections with proper configurations"""
<<<<<<< HEAD
        if self.use_mock or self.db is None:
            # Initialize mock collections
            if not hasattr(self, '_mock_data') or self._mock_data is None:
                self._mock_data = {}
=======
        if self.use_mock:
            # Initialize mock collections
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            self._mock_data["incidents"] = []
            self._mock_data["decisions"] = []
            self._mock_data["audit"] = []
            self._mock_data["signals_ts"] = []
            self._mock_data["decision_log"] = []
<<<<<<< HEAD
            self._mock_data["decision_bundles"] = []
            self._mock_data["signals"] = []
            self._mock_data["time_series"] = []
            if "vector_embeddings" not in self._mock_data:
                self._mock_data["vector_embeddings"] = {}
            print("ℹ️  MongoDB mock mode: collections initialized")
=======
            print("MongoDB mock mode: collections initialized")
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            return
        
        # Check if db is available
        if self.db is None:
            print("[WARN] MongoDB db is None, falling back to mock mode")
            self.use_mock = True
<<<<<<< HEAD
            if not hasattr(self, '_mock_data') or self._mock_data is None:
                self._mock_data = {}
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            self._mock_data["incidents"] = []
            self._mock_data["decisions"] = []
            self._mock_data["audit"] = []
            self._mock_data["signals_ts"] = []
            self._mock_data["decision_log"] = []
<<<<<<< HEAD
            self._mock_data["decision_bundles"] = []
            self._mock_data["signals"] = []
            self._mock_data["time_series"] = []
            if "vector_embeddings" not in self._mock_data:
                self._mock_data["vector_embeddings"] = {}
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            return
        
        try:
            # Time-series collection for signals
            await self._create_timeseries_collection("signals_ts", "timestamp", "meta")
            
            # Raw signals collection with TTL (24 hours)
            await self._create_ttl_collection("signals", "timestamp", hours=24)
            
            # Decisions collection with TTL
            await self._create_ttl_collection("decisions", "created_at", days=90)
            
            # Incidents collection
            await self._create_collection_with_indexes("incidents", [
                ("incident_id", ASCENDING, True),  # Unique index
                ("priority_score", DESCENDING, False),
                ("conflict_score", DESCENDING, False)
            ])
            
            # Decisions collection indexes
            await self._create_indexes("decisions", [
                ("priority_score", DESCENDING, False),
                ("conflict_score", DESCENDING, False)
            ])
            
            # Audit collection
            await self._create_collection_with_indexes("audit", [
                ("audit_id", ASCENDING, True),  # Unique index
                ("timestamp", DESCENDING, False)
            ])
            
            # Decision log collection
            await self._create_collection_with_indexes("decision_log", [
                ("bundle_id", ASCENDING, True),  # Unique index
                ("incident_id", ASCENDING, False),
                ("timestamp", DESCENDING, False),
                ("system_recommendation.action", ASCENDING, False)
            ])
            
            # Vector search collection
            await self._create_vector_search_collection("vector_signals")
            
            # Change streams enabled by default in MongoDB
            print("MongoDB collections initialized")
        except Exception as e:
            print(f"Collection initialization error: {e}")
    
    async def _create_ttl_collection(
        self,
        collection_name: str,
        field: str,
        days: int = None,
        hours: int = None
    ):
        """Create collection with TTL index"""
        if self.use_mock or self.db is None:
            return
        try:
            collection = self.db[collection_name]
            if hours:
                expire_seconds = hours * 60 * 60
            elif days:
                expire_seconds = days * 24 * 60 * 60
            else:
                expire_seconds = 24 * 60 * 60  # Default 24 hours
            
            await collection.create_index(
                [(field, ASCENDING)],
                expireAfterSeconds=expire_seconds,
                name=f"ttl_{field}"
            )
        except Exception as e:
            print(f"TTL index creation error for {collection_name}: {e}")
    
    async def _create_timeseries_collection(
        self,
        collection_name: str,
        time_field: str = "timestamp",
        meta_field: str = "metadata"
    ):
        """Create time-series collection"""
        if self.use_mock or self.db is None:
            return
        try:
            # Check if exists
            collections = await self.db.list_collection_names()
            if collection_name in collections:
                return
            
            await self.db.create_collection(
                collection_name,
                timeseries={
                    "timeField": time_field,
                    "metaField": meta_field,
                    "granularity": "seconds"
                }
            )
            
            # Create index for queries
            await self.db[collection_name].create_index([(time_field, DESCENDING)])
        except CollectionInvalid:
            # Collection already exists
            pass
        except Exception as e:
            print(f"Time-series collection creation error: {e}")
    
    async def _create_collection_with_indexes(
        self,
        collection_name: str,
        indexes: List[tuple]
    ):
        """Create collection and add indexes"""
        if self.use_mock or self.db is None:
            return
        try:
            # Collection will be created automatically on first insert
            # Just ensure indexes exist
            collection = self.db[collection_name]
            for field, direction, unique in indexes:
                try:
                    await collection.create_index(
                        [(field, direction)],
                        unique=unique,
                        name=f"idx_{field}_{'unique' if unique else 'normal'}"
                    )
                except Exception as e:
                    print(f"Index creation error for {collection_name}.{field}: {e}")
        except Exception as e:
            print(f"Collection creation error for {collection_name}: {e}")
    
    async def _create_indexes(
        self,
        collection_name: str,
        indexes: List[tuple]
    ):
        """Add indexes to existing collection"""
        if self.use_mock or self.db is None:
            return
        try:
            collection = self.db[collection_name]
            for field, direction, unique in indexes:
                try:
                    await collection.create_index(
                        [(field, direction)],
                        unique=unique,
                        name=f"idx_{field}_{'unique' if unique else 'normal'}"
                    )
                except Exception as e:
                    print(f"Index creation error for {collection_name}.{field}: {e}")
        except Exception as e:
            print(f"Index creation error for {collection_name}: {e}")
    
    async def _create_vector_search_collection(self, collection_name: str):
        """Create collection with vector search index"""
        if self.use_mock or self.db is None:
            return
        try:
            collection = self.db[collection_name]
            
            # Create vector search index (requires Atlas)
            # Note: This would typically be done via Atlas UI or API
            # Here we create a regular index as fallback
            await collection.create_index([("embedding", "2dsphere")])
            
            # Create text index for search
            await collection.create_index([("text", "text")])
        except Exception as e:
            print(f"Vector search index creation error: {e}")
    
    async def insert_decision(self, decision: Dict[str, Any]) -> str:
        """Insert decision with TTL"""
<<<<<<< HEAD
        decision["created_at"] = datetime.now(timezone.utc)
=======
        decision["created_at"] = datetime.utcnow()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
        if self.use_mock or self.db is None:
            decision["_id"] = f"mock_{len(self._mock_data['decisions'])}"
            self._mock_data["decisions"].append(decision)
            return decision["_id"]
        
        result = await self.db["decisions"].insert_one(decision)
        return str(result.inserted_id)
    
    async def insert_signal(self, signal: Dict[str, Any]) -> str:
        """Insert signal with TTL"""
<<<<<<< HEAD
        # Preserve original timestamp if provided, otherwise use current time
        if "timestamp" not in signal:
            signal["timestamp"] = datetime.now(timezone.utc)
        elif isinstance(signal["timestamp"], str):
            # Convert ISO string to datetime if needed
            try:
                # Handle ISO format strings
                ts_str = signal["timestamp"].replace("Z", "+00:00")
                signal["timestamp"] = datetime.fromisoformat(ts_str)
            except:
                signal["timestamp"] = datetime.now(timezone.utc)
        
        if self.use_mock or self.db is None:
            # Ensure mock data is initialized
            if not hasattr(self, '_mock_data') or self._mock_data is None:
                self._mock_data = {}
            if "signals" not in self._mock_data:
                self._mock_data["signals"] = []
            if "signals_ts" not in self._mock_data:
                self._mock_data["signals_ts"] = []
            
            signal_id = signal.get("signal_id") or f"mock_{len(self._mock_data['signals'])}"
            signal["_id"] = signal_id
            signal["signal_id"] = signal_id
            self._mock_data["signals"].append(signal.copy())
=======
        signal["timestamp"] = datetime.utcnow()
        
        if self.use_mock or self.db is None:
            signal["_id"] = f"mock_{len(self._mock_data['signals'])}"
            self._mock_data["signals"].append(signal)
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            # Also add to time-series mock
            ts_signal = {
                "timestamp": signal["timestamp"],
                "meta": {
<<<<<<< HEAD
                    "signal_id": signal_id,
=======
                    "signal_id": signal.get("signal_id", signal["_id"]),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                    "signal_type": signal.get("signal_type", "unknown")
                },
                "value": signal.get("value", 0)
            }
            self._mock_data["signals_ts"].append(ts_signal)
<<<<<<< HEAD
            return signal_id
=======
            return signal["_id"]
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
        # Insert into raw signals collection (with TTL)
        result = await self.db["signals"].insert_one(signal)
        
        # Also insert into time-series collection
        ts_signal = {
            "timestamp": signal["timestamp"],
            "meta": {
                "signal_id": signal.get("signal_id", str(result.inserted_id)),
                "signal_type": signal.get("signal_type", "unknown"),
                "source": signal.get("source", "unknown")
            },
            "value": signal.get("value", 0)
        }
        await self.db["signals_ts"].insert_one(ts_signal)
        
        return str(result.inserted_id)
    
    async def insert_incident(self, incident: Dict[str, Any]) -> str:
        """Insert incident"""
<<<<<<< HEAD
        incident.setdefault("created_at", datetime.now(timezone.utc))
        
        if self.use_mock or self.db is None:
            # Ensure mock data is initialized
            if not hasattr(self, '_mock_data') or self._mock_data is None:
                self._mock_data = {"incidents": []}
            if "incidents" not in self._mock_data:
                self._mock_data["incidents"] = []
                
            incident["_id"] = f"inc_{len(self._mock_data['incidents'])}"
            self._mock_data["incidents"].append(incident)
            return incident.get("incident_id", incident["_id"])
=======
        incident.setdefault("created_at", datetime.utcnow())
        
        if self.use_mock or self.db is None:
            incident["_id"] = f"inc_{len(self._mock_data['incidents'])}"
            self._mock_data["incidents"].append(incident)
            return incident["_id"]
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
        result = await self.db["incidents"].insert_one(incident)
        return str(result.inserted_id)
    
    async def update_incident_embedding(
        self,
        incident_id: str,
        embedding: List[float],
        embedding_text: str
    ):
        """Update incident with embedding"""
        if self.use_mock:
            # Store in mock data
            for incident in self._mock_data["incidents"]:
                if incident.get("_id") == incident_id or incident.get("incident_id") == incident_id:
                    incident["embedding"] = embedding
                    incident["embedding_text"] = embedding_text
                    break
            return
        
        await self.db["incidents"].update_one(
            {"$or": [{"_id": incident_id}, {"incident_id": incident_id}]},
            {
                "$set": {
                    "embedding": embedding,
                    "embedding_text": embedding_text,
<<<<<<< HEAD
                    "embedding_updated_at": datetime.now(timezone.utc)
=======
                    "embedding_updated_at": datetime.utcnow()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                }
            }
        )
    
    async def vector_search_similar_incidents(
        self,
        query_embedding: List[float],
        exclude_incident_id: Optional[str] = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Vector search for similar incidents using Atlas Vector Search
        Falls back to cosine similarity if vector search not available
        """
        if self.use_mock:
            return self._mock_vector_search(query_embedding, exclude_incident_id, limit)
        
        try:
            # Try Atlas Vector Search first
            pipeline = [
                {
                    "$vectorSearch": {
                        "index": "incident_vector_index",
                        "path": "embedding",
                        "queryVector": query_embedding,
                        "numCandidates": limit * 10,
                        "limit": limit + (1 if exclude_incident_id else 0)
                    }
                },
                {
                    "$project": {
                        "_id": 1,
                        "incident_id": 1,
                        "hypotheses": 1,
                        "key_signals": 1,
                        "priority_score": 1,
                        "conflict_score": 1,
                        "embedding_text": 1,
                        "score": {"$meta": "vectorSearchScore"}
                    }
                }
            ]
            
            if exclude_incident_id:
                pipeline.insert(1, {
                    "$match": {
                        "incident_id": {"$ne": exclude_incident_id}
                    }
                })
            
            collection = self.db["incidents"]
            cursor = collection.aggregate(pipeline)
            results = await cursor.to_list(length=limit + 1)
            
            # Filter out excluded incident if present
            if exclude_incident_id:
                results = [
                    r for r in results
                    if r.get("incident_id") != exclude_incident_id
                ][:limit]
            
            return results[:limit]
            
        except Exception as e:
            print(f"Atlas Vector Search error, using cosine similarity fallback: {e}")
            return await self._cosine_similarity_search(query_embedding, exclude_incident_id, limit)
    
    async def _cosine_similarity_search(
        self,
        query_embedding: List[float],
        exclude_incident_id: Optional[str],
        limit: int
    ) -> List[Dict[str, Any]]:
        """Fallback: cosine similarity search"""
        import numpy as np
        
        # Get all incidents with embeddings
        query = {"embedding": {"$exists": True}}
        if exclude_incident_id:
            query["incident_id"] = {"$ne": exclude_incident_id}
        
        cursor = self.db["incidents"].find(query)
        all_incidents = await cursor.to_list(length=1000)
        
        # Calculate similarities
        similarities = []
        query_vec = np.array(query_embedding)
        
        for incident in all_incidents:
            embedding = incident.get("embedding")
            if embedding:
                incident_vec = np.array(embedding)
                similarity = float(np.dot(query_vec, incident_vec) / (
                    np.linalg.norm(query_vec) * np.linalg.norm(incident_vec)
                ))
                similarities.append({
                    **incident,
                    "score": similarity
                })
        
        # Sort by similarity and return top k
        similarities.sort(key=lambda x: x["score"], reverse=True)
        return similarities[:limit]
    
    def _mock_vector_search(
        self,
        query_embedding: List[float],
        exclude_incident_id: Optional[str],
        limit: int
    ) -> List[Dict[str, Any]]:
        """Mock vector search using cosine similarity"""
        import numpy as np
        
        query_vec = np.array(query_embedding)
        similarities = []
        
        for incident in self._mock_data["incidents"]:
            if exclude_incident_id and incident.get("incident_id") == exclude_incident_id:
                continue
            
            embedding = incident.get("embedding")
            if embedding:
                incident_vec = np.array(embedding)
                similarity = float(np.dot(query_vec, incident_vec) / (
                    np.linalg.norm(query_vec) * np.linalg.norm(incident_vec)
                ))
                similarities.append({
                    **incident,
                    "score": similarity
                })
        
        similarities.sort(key=lambda x: x["score"], reverse=True)
        return similarities[:limit]
    
    async def get_incident(self, incident_id: str) -> Optional[Dict[str, Any]]:
        """Get incident by ID"""
        if self.use_mock:
            for incident in self._mock_data["incidents"]:
                if incident.get("_id") == incident_id or incident.get("incident_id") == incident_id:
                    return incident
            return None
        
        incident = await self.db["incidents"].find_one({
            "$or": [
                {"_id": incident_id},
                {"incident_id": incident_id}
            ]
        })
        return incident
    
    async def insert_decision_bundle(self, bundle: Dict[str, Any]) -> str:
        """Insert decision bundle into decision_log collection"""
<<<<<<< HEAD
        bundle.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
=======
        bundle.setdefault("timestamp", datetime.utcnow().isoformat())
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
        if self.use_mock:
            bundle["_id"] = bundle.get("bundle_id", f"bundle_{len(self._mock_data['decision_log'])}")
            self._mock_data["decision_log"].append(bundle)
            return bundle["bundle_id"]
        
        result = await self.db["decision_log"].insert_one(bundle)
        return bundle.get("bundle_id", str(result.inserted_id))
    
    async def get_decision_bundle(self, bundle_id: str) -> Optional[Dict[str, Any]]:
        """Get decision bundle by ID"""
        if self.use_mock:
            for bundle in self._mock_data["decision_log"]:
                if bundle.get("bundle_id") == bundle_id or bundle.get("_id") == bundle_id:
                    return bundle
            return None
        
        bundle = await self.db["decision_log"].find_one({
            "$or": [
                {"bundle_id": bundle_id},
                {"_id": bundle_id}
            ]
        })
        return bundle
    
    async def get_decision_bundles_for_incident(
        self,
        incident_id: str,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get all decision bundles for an incident, sorted by timestamp (newest first)"""
<<<<<<< HEAD
        if self.use_mock or self.db is None:
            # Check both decision_bundles and decision_log in mock data
            bundles = []
            if "decision_bundles" in self._mock_data:
                bundles.extend([
                    bundle for bundle in self._mock_data["decision_bundles"]
                    if bundle.get("incident_id") == incident_id
                ])
            if "decision_log" in self._mock_data:
                bundles.extend([
                    bundle for bundle in self._mock_data["decision_log"]
                    if bundle.get("incident_id") == incident_id and bundle.get("bundle_id")
                ])
            bundles.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
            return bundles[:limit]
        
        # Try decision_bundles collection first
        try:
            cursor = self.db["decision_bundles"].find(
                {"incident_id": incident_id}
            ).sort("timestamp", DESCENDING).limit(limit)
            bundles = await cursor.to_list(length=limit)
            if bundles:
                return bundles
        except Exception as e:
            print(f"Warning: Error querying decision_bundles collection: {e}")
        
        # Fallback to decision_log collection
        try:
            cursor = self.db["decision_log"].find(
                {"incident_id": incident_id, "bundle_id": {"$exists": True}}
            ).sort("timestamp", DESCENDING).limit(limit)
            bundles = await cursor.to_list(length=limit)
            return bundles
        except Exception as e:
            print(f"Warning: Error querying decision_log collection: {e}")
            return []
=======
        if self.use_mock:
            bundles = [
                bundle for bundle in self._mock_data["decision_log"]
                if bundle.get("incident_id") == incident_id
            ]
            bundles.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
            return bundles[:limit]
        
        cursor = self.db["decision_log"].find(
            {"incident_id": incident_id}
        ).sort("timestamp", DESCENDING).limit(limit)
        bundles = await cursor.to_list(length=limit)
        return bundles
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    
    async def update_decision_bundle(
        self,
        bundle_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """Update decision bundle (e.g., add new log entry, update evidence requests)"""
        if self.use_mock:
            for bundle in self._mock_data["decision_log"]:
                if bundle.get("bundle_id") == bundle_id or bundle.get("_id") == bundle_id:
                    bundle.update(updates)
                    return True
            return False
        
        result = await self.db["decision_log"].update_one(
            {"$or": [{"bundle_id": bundle_id}, {"_id": bundle_id}]},
            {"$set": updates}
        )
        return result.matched_count > 0
    
    async def append_decision_log_entry(
        self,
        bundle_id: str,
        log_entry: Dict[str, Any]
    ) -> bool:
        """Append a new entry to decision_log array within a bundle"""
        if self.use_mock:
            for bundle in self._mock_data["decision_log"]:
                if bundle.get("bundle_id") == bundle_id or bundle.get("_id") == bundle_id:
                    if "decision_log" not in bundle:
                        bundle["decision_log"] = []
                    bundle["decision_log"].append(log_entry)
                    return True
            return False
        
        result = await self.db["decision_log"].update_one(
            {"$or": [{"bundle_id": bundle_id}, {"_id": bundle_id}]},
            {"$push": {"decision_log": log_entry}}
        )
        return result.matched_count > 0
    
    async def insert_audit_record(self, audit: Dict[str, Any]) -> str:
        """Insert audit record"""
<<<<<<< HEAD
        audit.setdefault("timestamp", datetime.now(timezone.utc))
=======
        audit.setdefault("timestamp", datetime.utcnow())
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
        if self.use_mock:
            audit["_id"] = f"audit_{len(self._mock_data['audit'])}"
            self._mock_data["audit"].append(audit)
            return audit["_id"]
        
        result = await self.db["audit"].insert_one(audit)
        return str(result.inserted_id)
    
    async def insert_timeseries_metric(self, metric: Dict[str, Any]):
        """Insert time-series metric"""
<<<<<<< HEAD
        metric["timestamp"] = datetime.now(timezone.utc)
=======
        metric["timestamp"] = datetime.utcnow()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        metric["metadata"] = metric.get("metadata", {})
        
        if self.use_mock:
            metric["_id"] = f"mock_{len(self._mock_data['time_series'])}"
            self._mock_data["time_series"].append(metric)
            return
        
        await self.db["metrics"].insert_one(metric)
    
    async def vector_search(
        self,
        query_vector: List[float],
        limit: int = 10,
        collection: str = "vector_signals"
    ) -> List[Dict[str, Any]]:
        """Atlas Vector Search"""
        if self.use_mock:
            # Mock vector search
            results = []
            for i, item in enumerate(list(self._mock_data["vector_embeddings"].values())[:limit]):
                # Simulate similarity score
                results.append({
                    **item,
                    "similarity": 0.9 - (i * 0.1)
                })
            return results
        
        try:
            # Atlas Vector Search aggregation pipeline
            pipeline = [
                {
                    "$vectorSearch": {
                        "index": "vector_index",
                        "path": "embedding",
                        "queryVector": query_vector,
                        "numCandidates": limit * 10,
                        "limit": limit
                    }
                },
                {
                    "$project": {
                        "_id": 1,
                        "text": 1,
                        "metadata": 1,
                        "score": {"$meta": "vectorSearchScore"}
                    }
                }
            ]
            
            collection_obj = self.db[collection]
            cursor = collection_obj.aggregate(pipeline)
            results = await cursor.to_list(length=limit)
            return results
        except Exception as e:
            print(f"Vector search error, using mock: {e}")
            return await self.vector_search(query_vector, limit, collection)  # Recursive mock
    
    async def insert_vector_document(
        self,
        text: str,
        embedding: List[float],
        metadata: Dict[str, Any],
        collection: str = "vector_signals"
    ) -> str:
        """Insert document with vector embedding"""
        document = {
            "text": text,
            "embedding": embedding,
            "metadata": metadata,
<<<<<<< HEAD
            "created_at": datetime.now(timezone.utc)
=======
            "created_at": datetime.utcnow()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        }
        
        if self.use_mock:
            doc_id = f"mock_{len(self._mock_data['vector_embeddings'])}"
            document["_id"] = doc_id
            self._mock_data["vector_embeddings"][doc_id] = document
            return doc_id
        
        result = await self.db[collection].insert_one(document)
        return str(result.inserted_id)
    
    async def watch_changes(
        self,
        collection: str,
        pipeline: Optional[List[Dict[str, Any]]] = None
    ) -> AsyncIterator[Dict[str, Any]]:
        """Watch collection changes using Change Streams"""
        if self.use_mock:
            # Mock change stream - yield periodic updates
            import asyncio
            while True:
                await asyncio.sleep(5)
                yield {
                    "operationType": "insert",
                    "fullDocument": {
<<<<<<< HEAD
                        "_id": f"mock_change_{datetime.now(timezone.utc).timestamp()}",
                        "collection": collection,
                        "timestamp": datetime.now(timezone.utc).isoformat()
=======
                        "_id": f"mock_change_{datetime.utcnow().timestamp()}",
                        "collection": collection,
                        "timestamp": datetime.utcnow().isoformat()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                    }
                }
        
        try:
            change_stream = self.db[collection].watch(pipeline or [])
            async for change in change_stream:
                yield change
        except Exception as e:
            print(f"Change stream error: {e}")
            # Fallback to mock
            async for change in self.watch_changes(collection, pipeline):
                yield change
    
    async def get_recent_decisions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent decisions"""
        if self.use_mock:
            return sorted(
                self._mock_data["decisions"],
<<<<<<< HEAD
                key=lambda x: x.get("created_at", datetime.now(timezone.utc)),
=======
                key=lambda x: x.get("created_at", datetime.utcnow()),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                reverse=True
            )[:limit]
        
        cursor = self.db["decisions"].find().sort("created_at", DESCENDING).limit(limit)
        return await cursor.to_list(length=limit)
    
    async def get_recent_signals(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent signals"""
        if self.use_mock:
            return sorted(
                self._mock_data["signals"],
<<<<<<< HEAD
                key=lambda x: x.get("timestamp", datetime.now(timezone.utc)),
=======
                key=lambda x: x.get("timestamp", datetime.utcnow()),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                reverse=True
            )[:limit]
        
        cursor = self.db["signals"].find().sort("timestamp", DESCENDING).limit(limit)
        return await cursor.to_list(length=limit)
    
    async def get_timeseries_metrics(
        self,
        start_time: datetime,
        end_time: datetime,
        metric_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get time-series metrics"""
        query = {
            "timestamp": {
                "$gte": start_time,
                "$lte": end_time
            }
        }
        if metric_type:
            query["metadata.metric_type"] = metric_type
        
        if self.use_mock:
            return [
                m for m in self._mock_data["time_series"]
<<<<<<< HEAD
                if start_time <= m.get("timestamp", datetime.now(timezone.utc)) <= end_time
=======
                if start_time <= m.get("timestamp", datetime.utcnow()) <= end_time
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            ]
        
        cursor = self.db["metrics"].find(query).sort("timestamp", ASCENDING)
        return await cursor.to_list(length=1000)
    
    async def get_database_health(self) -> Dict[str, Any]:
        """Get database health including collections and indexes"""
        if self.use_mock:
            return {
                "status": "mock",
                "collections": list(self._mock_data.keys()),
                "indexes": {},
                "mock_mode": True
            }
        
        try:
            collections_info = {}
            all_indexes = {}
            
            # Get all collections
            collections = await self.db.list_collection_names()
            
            for collection_name in collections:
                collection = self.db[collection_name]
                
                # Get collection stats
                stats = await self.db.command("collStats", collection_name)
                
                # Get indexes
                indexes = await collection.list_indexes().to_list(length=100)
                index_list = []
                for idx in indexes:
                    index_info = {
                        "name": idx.get("name", "unknown"),
                        "keys": dict(idx.get("key", {})),
                        "unique": idx.get("unique", False)
                    }
                    if "expireAfterSeconds" in idx:
                        index_info["ttl_seconds"] = idx["expireAfterSeconds"]
                    index_list.append(index_info)
                
                collections_info[collection_name] = {
                    "count": stats.get("count", 0),
                    "size": stats.get("size", 0),
                    "indexes": index_list,
                    "index_count": len(index_list)
                }
                all_indexes[collection_name] = index_list
            
            return {
                "status": "connected",
                "database": self.db_name,
                "collections": collections_info,
                "total_collections": len(collections),
                "indexes": all_indexes
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }

