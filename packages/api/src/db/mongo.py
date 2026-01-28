"""
MongoDB Connection Singleton
Provides a single connection instance for the application
"""
import os
import asyncio
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import ServerSelectionTimeoutError
<<<<<<< HEAD
from core.config import config
=======
from config import config
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019


class MongoConnection:
    """Singleton MongoDB connection manager"""
    
    _instance: Optional['MongoConnection'] = None
    _client: Optional[AsyncIOMotorClient] = None
    _db: Optional[AsyncIOMotorDatabase] = None
    _connected: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
<<<<<<< HEAD
            self.uri = config.MONGODB_URI or ""
            self.db_name = config.MONGODB_DB
            self.use_mock = not config.should_use_real_mongo() or not self.uri
=======
            self.uri = config.MONGODB_URI
            self.db_name = config.MONGODB_DB
            self.use_mock = config.USE_MOCK_MONGODB or not self.uri
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    
    async def connect(self) -> AsyncIOMotorDatabase:
        """
        Connect to MongoDB and return database instance
        
        Returns:
            AsyncIOMotorDatabase instance
        
        Raises:
            Exception: If connection fails
        """
        if self._connected and self._db is not None:
            return self._db
        
        if self.use_mock:
            # Return None for mock mode - repository will handle mock data
            return None
        
        try:
            # Connection settings optimized for MongoDB Atlas
            self._client = AsyncIOMotorClient(
                self.uri,
                serverSelectionTimeoutMS=30000,
                connectTimeoutMS=20000,
                socketTimeoutMS=30000,
                maxPoolSize=50,
                minPoolSize=10,
                maxIdleTimeMS=45000,
                retryWrites=True,
                retryReads=True
            )
            
            # Test connection with timeout
            await asyncio.wait_for(
                self._client.admin.command('ping'),
                timeout=30.0
            )
            
            self._db = self._client[self.db_name]
            self._connected = True
            print(f"✅ MongoDB connected: {self.db_name}")
            return self._db
            
        except asyncio.TimeoutError:
            error_msg = "MongoDB connection timeout (30s)"
            print(f"❌ {error_msg}")
            raise ConnectionError(error_msg)
        except ServerSelectionTimeoutError as e:
            error_msg = f"MongoDB server selection timeout: {str(e)[:200]}"
            print(f"❌ {error_msg}")
            raise ConnectionError(error_msg)
        except Exception as e:
            error_msg = f"MongoDB connection error: {type(e).__name__}: {str(e)[:200]}"
            print(f"❌ {error_msg}")
            raise ConnectionError(error_msg)
    
    async def disconnect(self):
        """Disconnect from MongoDB"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            self._connected = False
            print("MongoDB disconnected")
    
    async def get_db(self) -> Optional[AsyncIOMotorDatabase]:
        """
        Get database instance (connects if not already connected)
        Uses short timeout to avoid hanging - returns None if connection fails
        
        Returns:
            AsyncIOMotorDatabase or None (if mock mode or connection fails)
        """
        if self.use_mock:
            return None
        
        # If already connected, return immediately
        if self._connected and self._db is not None:
            return self._db
        
        # Try to connect with short timeout to avoid hanging
        try:
            await asyncio.wait_for(self.connect(), timeout=2.0)
            return self._db
        except (asyncio.TimeoutError, ConnectionError, Exception) as e:
            # Connection failed or timed out - return None so repository can use mock
            print(f"[WARN] get_db() connection failed: {type(e).__name__}, using mock mode")
            return None
    
    async def health_check(self) -> dict:
        """
        Check MongoDB connection health
        
        Returns:
            Dict with status information
        """
        if self.use_mock:
            return {"status": "mock", "available": True}
        
        if not self._client:
            return {"status": "not_connected", "available": False}
        
        try:
            await asyncio.wait_for(
                self._client.admin.command('ping'),
                timeout=5.0
            )
            return {"status": "connected", "available": True, "database": self.db_name}
        except asyncio.TimeoutError:
            return {"status": "timeout", "available": False}
        except Exception as e:
            return {"status": "error", "available": False, "error": str(e)}


# Global singleton instance
mongo_connection = MongoConnection()


# Convenience functions
async def get_db() -> Optional[AsyncIOMotorDatabase]:
    """Get MongoDB database instance"""
    return await mongo_connection.get_db()


async def connect() -> AsyncIOMotorDatabase:
    """Connect to MongoDB"""
    return await mongo_connection.connect()


async def disconnect():
    """Disconnect from MongoDB"""
    await mongo_connection.disconnect()


async def health_check() -> dict:
    """Check MongoDB health"""
    return await mongo_connection.health_check()

