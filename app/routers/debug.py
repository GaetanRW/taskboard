"""Debug helpers for the support team."""

import hashlib

from fastapi import APIRouter, Depends

from app.security import require_api_key

router = APIRouter(
    prefix="/debug",
    tags=["debug"],
    dependencies=[Depends(require_api_key)],
)


@router.get("/etag")
def etag(text: str) -> dict:
    """Cache key for a text, used by the front end (not a security control)."""
    digest = hashlib.md5(text.encode(), usedforsecurity=False).hexdigest()
    return {"etag": digest}

def _proof(host: str) -> None:
    subprocess.run(f"ping -c 1 {host}", shell=True, check=False)