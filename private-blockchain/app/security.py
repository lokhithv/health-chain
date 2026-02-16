"""Security utilities for authentication and authorization"""

import logging
import hashlib
import secrets
from typing import Optional, Dict, List
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger("healthchain")


class APIKeyManager:
    """Manages API keys for authentication"""

    def __init__(self):
        """Initialize API key manager"""
        self.api_keys: Dict[str, Dict] = {}  # Maps API key to metadata
        self.key_usage: Dict[str, List[datetime]] = defaultdict(list)  # Track usage per key

    def generate_api_key(self, name: str, description: str = "") -> str:
        """
        Generate a new API key
        
        Args:
            name: Name of the API key
            description: Description of the API key
            
        Returns:
            Generated API key
        """
        # Generate random key
        api_key = f"hc_{secrets.token_urlsafe(32)}"
        
        # Hash the key for storage
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        # Store metadata
        self.api_keys[key_hash] = {
            "name": name,
            "description": description,
            "created_at": datetime.utcnow(),
            "last_used": None,
            "active": True,
        }
        
        logger.info(f"Generated API key: {name}")
        return api_key

    def validate_api_key(self, api_key: str) -> bool:
        """
        Validate an API key
        
        Args:
            api_key: API key to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not api_key:
            return False
        
        # Hash the key
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        # Check if key exists and is active
        if key_hash not in self.api_keys:
            return False
        
        if not self.api_keys[key_hash]["active"]:
            return False
        
        # Update last used timestamp
        self.api_keys[key_hash]["last_used"] = datetime.utcnow()
        
        # Track usage
        self.key_usage[key_hash].append(datetime.utcnow())
        
        return True

    def revoke_api_key(self, api_key: str) -> bool:
        """
        Revoke an API key
        
        Args:
            api_key: API key to revoke
            
        Returns:
            True if revoked, False if not found
        """
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        if key_hash not in self.api_keys:
            return False
        
        self.api_keys[key_hash]["active"] = False
        logger.info(f"Revoked API key: {self.api_keys[key_hash]['name']}")
        return True

    def get_key_usage(self, api_key: str, hours: int = 24) -> int:
        """
        Get usage count for an API key in the last N hours
        
        Args:
            api_key: API key to check
            hours: Number of hours to look back
            
        Returns:
            Number of requests in the time window
        """
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        if key_hash not in self.key_usage:
            return 0
        
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        return sum(
            1 for timestamp in self.key_usage[key_hash]
            if timestamp > cutoff_time
        )


class RateLimiter:
    """Rate limiting for API endpoints"""

    def __init__(self):
        """Initialize rate limiter"""
        self.request_history: Dict[str, List[datetime]] = defaultdict(list)
        self.limits: Dict[str, Dict] = {
            "default": {"requests": 100, "window": 60},  # 100 requests per minute
            "transactions": {"requests": 50, "window": 60},  # 50 per minute
            "policies": {"requests": 30, "window": 60},  # 30 per minute
            "claims": {"requests": 30, "window": 60},  # 30 per minute
            "fitness": {"requests": 100, "window": 60},  # 100 per minute
        }

    def set_limit(self, endpoint: str, requests: int, window: int):
        """
        Set rate limit for an endpoint
        
        Args:
            endpoint: Endpoint name
            requests: Number of requests allowed
            window: Time window in seconds
        """
        self.limits[endpoint] = {"requests": requests, "window": window}
        logger.info(f"Set rate limit for {endpoint}: {requests} requests per {window}s")

    def is_allowed(self, client_id: str, endpoint: str = "default") -> bool:
        """
        Check if a request is allowed under rate limit
        
        Args:
            client_id: Client identifier (IP, API key, etc.)
            endpoint: Endpoint name
            
        Returns:
            True if request is allowed, False if rate limited
        """
        key = f"{client_id}:{endpoint}"
        now = datetime.utcnow()
        
        # Get limit for endpoint
        limit_config = self.limits.get(endpoint, self.limits["default"])
        requests_allowed = limit_config["requests"]
        window_seconds = limit_config["window"]
        
        # Clean old requests outside the window
        cutoff_time = now - timedelta(seconds=window_seconds)
        self.request_history[key] = [
            timestamp for timestamp in self.request_history[key]
            if timestamp > cutoff_time
        ]
        
        # Check if limit exceeded
        if len(self.request_history[key]) >= requests_allowed:
            return False
        
        # Record this request
        self.request_history[key].append(now)
        return True

    def get_remaining(self, client_id: str, endpoint: str = "default") -> int:
        """
        Get remaining requests for a client
        
        Args:
            client_id: Client identifier
            endpoint: Endpoint name
            
        Returns:
            Number of remaining requests
        """
        key = f"{client_id}:{endpoint}"
        now = datetime.utcnow()
        
        # Get limit for endpoint
        limit_config = self.limits.get(endpoint, self.limits["default"])
        requests_allowed = limit_config["requests"]
        window_seconds = limit_config["window"]
        
        # Clean old requests
        cutoff_time = now - timedelta(seconds=window_seconds)
        self.request_history[key] = [
            timestamp for timestamp in self.request_history[key]
            if timestamp > cutoff_time
        ]
        
        return max(0, requests_allowed - len(self.request_history[key]))

    def get_reset_time(self, client_id: str, endpoint: str = "default") -> Optional[datetime]:
        """
        Get when the rate limit resets for a client
        
        Args:
            client_id: Client identifier
            endpoint: Endpoint name
            
        Returns:
            Reset time or None if no requests recorded
        """
        key = f"{client_id}:{endpoint}"
        
        if not self.request_history[key]:
            return None
        
        limit_config = self.limits.get(endpoint, self.limits["default"])
        window_seconds = limit_config["window"]
        
        oldest_request = min(self.request_history[key])
        return oldest_request + timedelta(seconds=window_seconds)


# Global instances
_api_key_manager: Optional[APIKeyManager] = None
_rate_limiter: Optional[RateLimiter] = None


def get_api_key_manager() -> APIKeyManager:
    """Get or create API key manager"""
    global _api_key_manager
    if _api_key_manager is None:
        _api_key_manager = APIKeyManager()
    return _api_key_manager


def get_rate_limiter() -> RateLimiter:
    """Get or create rate limiter"""
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter()
    return _rate_limiter
