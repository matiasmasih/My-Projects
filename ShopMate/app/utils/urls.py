"""Small URL helpers shared by the app factory and blueprints."""
from urllib.parse import urlparse


def safe_next_url(target):
    """Return target only if it is a local path (blocks open redirects)."""
    if not target:
        return None
    parsed = urlparse(target)
    if parsed.scheme or parsed.netloc:
        return None
    if not target.startswith("/") or target.startswith("//"):
        return None
    return target
