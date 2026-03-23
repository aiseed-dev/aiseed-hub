"""Image processing: WebP conversion, resize, EXIF removal."""

import io
import logging
import secrets

from PIL import Image

logger = logging.getLogger(__name__)

MAX_DIMENSION = 1600


def process_image(data: bytes) -> tuple[bytes, int, int]:
    """Convert image to WebP, resize to max 1600px, strip EXIF.

    Returns (webp_bytes, width, height).
    """
    img = Image.open(io.BytesIO(data))

    # Strip EXIF by re-creating without metadata
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
    else:
        img = img.convert("RGB")

    # Resize if larger than max dimension
    if img.width > MAX_DIMENSION or img.height > MAX_DIMENSION:
        img.thumbnail((MAX_DIMENSION, MAX_DIMENSION), Image.LANCZOS)

    buf = io.BytesIO()
    img.save(buf, format="WEBP", quality=85)
    return buf.getvalue(), img.width, img.height


def generate_image_id() -> str:
    return f"img_{secrets.token_hex(8)}"
