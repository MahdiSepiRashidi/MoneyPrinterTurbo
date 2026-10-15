"""R-9: public MP4 URL provider for the Buffer reel post.

Buffer has no upload endpoint (contracts/buffer-reel-post.md); a Reel's video
must be a **public, non-expiring, bot-unblocked URL** Buffer can fetch. This
module owns that seam:

- ``host_video(path, cfg) -> str`` returns a public URL for the given MP4.
- The backend is config-driven (``[supervisor] buffer_media_host``):
  - ``cloudinary`` (default) — unsigned/signed URL from a Cloudinary upload.
  - ``r2`` — a Cloudflare R2 (S3-compatible) public bucket URL.

Credentials are read from environment / config only (NFR-5); nothing is
hardcoded. The function is injectable for offline tests (the default returns
``None`` when a backend is unconfigured so the caller can fall back to a
pre-recorded public URL).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from loguru import logger

from supervisor.config import SupervisorConfig


class MediaHostError(RuntimeError):
    """A media host backend could not produce a public URL for the video."""


def _cloudinary_url(path: str, cfg: SupervisorConfig) -> Optional[str]:
    """Upload the MP4 to Cloudinary and return a public, non-expiring URL.

    Requires the operator's Cloudinary credentials (env vars); on a
    credential-less/dev run this returns ``None`` so the caller can fall back.
    """
    cloud = os.environ.get("CLOUDINARY_CLOUD_NAME", "").strip()
    api_key = os.environ.get("CLOUDINARY_API_KEY", "").strip()
    api_secret = os.environ.get("CLOUDINARY_API_SECRET", "").strip()
    if not (cloud and api_key and api_secret):
        logger.debug("R-9: cloudinary credentials not configured; no public URL")
        return None

    try:
        import requests  # noqa: PLC0415 - keep the dep optional at import
    except Exception:  # pragma: no cover
        raise MediaHostError("cloudinary backend needs the `requests` package")

    # Authenticated upload: the Cloudinary API requires the api_key/api_secret pair
    # (a signed/explicit upload) — an unsigned request only works against a public
    # preset, which would let anyone who knows the cloud name upload files whose
    # public URLs are later embedded in Buffer/Instagram posts.
    url = f"https://api.cloudinary.com/v1_1/{cloud}/upload"
    with open(path, "rb") as fh:
        files = {"file": (Path(path).name, fh, "video/mp4")}
        data = {
            "resource_type": "video",
            "folder": "ig-reel-supervisor",
            "api_key": api_key,
            "api_secret": api_secret,
        }
        response = requests.post(url, data=data, files=files, timeout=120)
    if response.status_code >= 400:
        raise MediaHostError(
            f"cloudinary upload failed ({response.status_code}): {response.text[:200]}"
        )
    payload = response.json()
    secure_url = payload.get("secure_url") or payload.get("url")
    if not secure_url:
        raise MediaHostError("cloudinary upload returned no URL")
    return secure_url


def _r2_url(path: str, cfg: SupervisorConfig) -> Optional[str]:
    """Upload the MP4 to a Cloudflare R2 public bucket and return its URL.

    Requires the operator's R2 credentials + bucket (env vars / config). Returns
    ``None`` when unconfigured so the caller can fall back.
    """
    endpoint = os.environ.get("R2_ENDPOINT", "").strip()
    access_key = os.environ.get("R2_ACCESS_KEY_ID", "").strip()
    secret_key = os.environ.get("R2_SECRET_ACCESS_KEY", "").strip()
    bucket = os.environ.get("R2_BUCKET", "").strip()
    public_base = os.environ.get("R2_PUBLIC_BASE", "").strip()
    if not (endpoint and access_key and secret_key and bucket):
        logger.debug("R-9: R2 credentials not configured; no public URL")
        return None

    try:
        import boto3  # noqa: PLC0415 - R2 is S3-compatible; boto3 is the client
    except Exception:
        raise MediaHostError("r2 backend needs the `boto3` package")

    client = boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
    )
    key = f"ig-reel-supervisor/{Path(path).name}"
    client.upload_file(path, bucket, key)
    base = public_base.rstrip("/") if public_base else f"{endpoint}/{bucket}"
    return f"{base}/{key}"


def host_video(path: str, cfg: SupervisorConfig) -> Optional[str]:
    """Return a public, non-expiring MP4 URL for ``path`` (R-9).

    Dispatches on ``cfg.buffer_media_host``. Returns ``None`` when the selected
    backend is unconfigured (the caller may fall back to a recorded public URL);
    raises ``MediaHostError`` on a genuine backend failure.
    """
    if not path or not Path(path).exists():
        raise MediaHostError(f"video file not found for media host: {path!r}")
    backend = str(getattr(cfg, "buffer_media_host", "cloudinary")).lower()
    if backend == "r2":
        return _r2_url(path, cfg)
    # default + anything unrecognized -> cloudinary
    return _cloudinary_url(path, cfg)


__all__ = ["MediaHostError", "host_video"]
