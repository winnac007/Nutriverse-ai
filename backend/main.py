"""Vercel FastAPI entry point. Set the Vercel project root to backend/."""
import os

if os.getenv("VERCEL") == "1":
    for key in ("MONGO_URL", "DB_NAME", "JWT_SECRET", "CORS_ORIGINS"):
        if not os.getenv(key, "").strip():
            raise RuntimeError(f"Missing {key}")
    uri = os.environ["MONGO_URL"]
    if not uri.startswith("mongodb+srv://") or "<db_password>" in uri:
        raise RuntimeError("Configure a complete Atlas SRV URI")
    origins = os.environ["CORS_ORIGINS"].split(",")
    if any(not origin.strip().startswith("https://") or "*" in origin for origin in origins):
        raise RuntimeError("Specify exact HTTPS frontend origins")
    if len(os.environ["JWT_SECRET"]) < 32:
        raise RuntimeError("Configure a strong JWT signing secret")

from app.main import app

__all__ = ["app"]
