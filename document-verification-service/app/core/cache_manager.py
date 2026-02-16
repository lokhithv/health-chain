"""
SQLite-based cache manager - replaces Redis for local development
No external dependencies required
"""
import sqlite3
import json
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from loguru import logger
from typing import Any, Optional

# Cache database path
CACHE_DB_PATH = Path(__file__).parent.parent.parent / "cache.db"


class CacheManager:
    """SQLite-based cache for queue and data storage"""
    
    def __init__(self, db_path: str = str(CACHE_DB_PATH)):
        self.db_path = db_path
        self.conn = None
        self._init_db()
    
    def _init_db(self):
        """Initialize SQLite database"""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            cursor = self.conn.cursor()
            
            # Create queue table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create cache table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cache (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    expires_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            self.conn.commit()
            logger.info(f"✅ Cache database initialized at {self.db_path}")
        except Exception as e:
            logger.error(f"❌ Failed to initialize cache database: {e}")
            raise
    
    async def rpop(self, queue_name: str) -> Optional[str]:
        """Pop item from right side of queue (FIFO)"""
        try:
            cursor = self.conn.cursor()
            
            # Get the oldest item
            cursor.execute("""
                SELECT id, item FROM queue 
                ORDER BY created_at ASC 
                LIMIT 1
            """)
            
            row = cursor.fetchone()
            if not row:
                return None
            
            item_id, item = row[0], row[1]
            
            # Delete the item
            cursor.execute("DELETE FROM queue WHERE id = ?", (item_id,))
            self.conn.commit()
            
            logger.debug(f"📤 Popped from queue: {item}")
            return item
        except Exception as e:
            logger.error(f"❌ Error popping from queue: {e}")
            return None
    
    async def lpush(self, queue_name: str, item: str) -> int:
        """Push item to left side of queue"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO queue (item) VALUES (?)",
                (item,)
            )
            self.conn.commit()
            logger.debug(f"📥 Pushed to queue: {item}")
            return 1
        except Exception as e:
            logger.error(f"❌ Error pushing to queue: {e}")
            return 0
    
    async def set(self, key: str, value: Any, ex: Optional[int] = None) -> bool:
        """Set cache value with optional expiration (in seconds)"""
        try:
            cursor = self.conn.cursor()
            
            # Convert value to JSON if not string
            if not isinstance(value, str):
                value = json.dumps(value)
            
            # Calculate expiration time
            expires_at = None
            if ex:
                expires_at = datetime.utcnow() + timedelta(seconds=ex)
            
            cursor.execute("""
                INSERT OR REPLACE INTO cache (key, value, expires_at)
                VALUES (?, ?, ?)
            """, (key, value, expires_at))
            
            self.conn.commit()
            logger.debug(f"💾 Cached: {key}")
            return True
        except Exception as e:
            logger.error(f"❌ Error setting cache: {e}")
            return False
    
    async def get(self, key: str) -> Optional[str]:
        """Get cache value"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT value, expires_at FROM cache WHERE key = ?
            """, (key,))
            
            row = cursor.fetchone()
            if not row:
                return None
            
            value, expires_at = row[0], row[1]
            
            # Check if expired
            if expires_at:
                if datetime.fromisoformat(expires_at) < datetime.utcnow():
                    # Delete expired entry
                    cursor.execute("DELETE FROM cache WHERE key = ?", (key,))
                    self.conn.commit()
                    return None
            
            logger.debug(f"✅ Cache hit: {key}")
            return value
        except Exception as e:
            logger.error(f"❌ Error getting cache: {e}")
            return None
    
    async def delete(self, key: str) -> int:
        """Delete cache entry"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM cache WHERE key = ?", (key,))
            self.conn.commit()
            logger.debug(f"🗑️ Deleted cache: {key}")
            return 1
        except Exception as e:
            logger.error(f"❌ Error deleting cache: {e}")
            return 0
    
    async def ping(self) -> bool:
        """Test connection"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT 1")
            logger.info("✅ Cache manager ping successful")
            return True
        except Exception as e:
            logger.error(f"❌ Cache manager ping failed: {e}")
            return False
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("🔌 Cache database connection closed")


# Global cache manager instance
_cache_manager: Optional[CacheManager] = None


async def get_cache_manager() -> CacheManager:
    """Get or create cache manager instance"""
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = CacheManager()
    return _cache_manager


async def close_cache_manager():
    """Close cache manager"""
    global _cache_manager
    if _cache_manager:
        _cache_manager.close()
        _cache_manager = None
