import logging
import urllib.parse
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

logger = logging.getLogger(__name__)


def create_mongo_client(uri: str | None):
    """Safely creates a Motor client, handling special characters in credentials."""
    if not uri:
        return None
    try:
        return AsyncIOMotorClient(uri)
    except Exception:
        if uri.startswith("mongodb") and "@" in uri:
            try:
                prefix, rest = uri.split("://", 1)
                user_pass, host_rest = rest.rsplit("@", 1)
                if ":" in user_pass:
                    user, password = user_pass.split(":", 1)
                    if any(c in password for c in ":/@#[]?"):
                        safe_pass = urllib.parse.quote_plus(password)
                        new_uri = f"{prefix}://{user}:{safe_pass}@{host_rest}"
                        return AsyncIOMotorClient(new_uri)
            except Exception:
                pass
        raise


try:
    client = create_mongo_client(settings.MONGO_URL)
    db = client[settings.DB_NAME] if client is not None else None
except Exception as exc:
    logger.warning("Failed to initialize MongoDB client on import: %s", exc)
    client = None
    db = None