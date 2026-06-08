"""
Centralized Redis connection configuration.
All Redis settings are defined here so that if the server address changes,
only this one file needs to be updated.
"""
from redis import Redis

# --- Redis Server Settings ---
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0

# --- Queue & Key Names ---
QUEUE_NAME = "solver-jobs"
RESULT_PREFIX = "results:"
RESULT_EXPIRY_SECONDS = 3600  # Auto-delete results after 1 hour


def get_redis_connection() -> Redis:
    """Create and return a Redis connection instance."""
    return Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB)
