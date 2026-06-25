"""Bounded and validated image-upload utilities."""

from hashlib import sha256

import cv2
from fastapi import HTTPException, UploadFile, status
import numpy as np

if __package__:
    from .config import settings
else:
    from config import settings


SUPPORTED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


async def decode_upload(file: UploadFile) -> tuple[np.ndarray, bytes]:
    if file.content_type not in SUPPORTED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only JPEG, PNG, and WebP images are supported.",
        )

    contents = await file.read(settings.max_upload_bytes + 1)
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded image is empty.")
    if len(contents) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="Uploaded image exceeds the size limit.")

    frame = cv2.imdecode(np.frombuffer(contents, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid image.")
    return frame, contents


def normalized_jpeg(frame: np.ndarray) -> tuple[bytes, str]:
    success, encoded = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if not success:
        raise HTTPException(status_code=500, detail="Unable to process enrollment image.")
    data = encoded.tobytes()
    return data, sha256(data).hexdigest()
