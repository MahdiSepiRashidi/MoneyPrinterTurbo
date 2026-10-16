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
import urllib.parse
from pathlib import Path
from typing import Optional

from loguru import logger

from supervisor.config import SupervisorConfig


class MediaHostError(RuntimeError):
    """A media host backend could not produce a public URL for the video."""


def _parse_cloudinary_url(url: str) -> tuple[str, str, str]:
    """Parse ``cloudinary://api_key:api_secret@cloud_name`` into (cloud, api_key, api_secret)."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "cloudinary":
        raise ValueError(f"invalid cloudinary URL scheme: {url!r}")
    cloud = parsed.hostname or ""
    api_key = parsed.username or ""
    api_secret = parsed.password or ""
    if not (cloud and api_key and api_secret):
        raise ValueError(f"cloudinary URL missing components: {url!r}")
    return cloud, api_key, api_secret


def _cloudinary_credentials(cfg: SupervisorConfig) -> Optional[tuple[str, str, str]]:
    """Return (cloud, api_key, api_secret) from env vars or config.toml cloudinary_url."""
    # 1) env vars (existing behavior)
    cloud = os.environ.get("CLOUDINARY_CLOUD_NAME", "").strip()
    api_key = os.environ.get("CLOUDINARY_API_KEY", "").strip()
    api_secret = os.environ.get("CLOUDINARY_API_SECRET", "").strip()
    if cloud and api_key and api_secret:
        return cloud, api_key, api_secret

    # 2) config.toml [supervisor] cloudinary_url
    cloudinary_url = getattr(cfg, "cloudinary_url", None)
    if cloudinary_url:
        try:
            return _parse_cloudinary_url(str(cloudinary_url))
        except Exception as exc:  # noqa: BLE001
            logger.warning("R-9: failed to parse cloudinary_url from config: {}", exc)

    return None


def _cloudinary_url(path: str, cfg: SupervisorConfig) -> Optional[str]:
    """Upload the MP4 to Cloudinary and return a public, non-expiring URL.

    Requires the operator's Cloudinary credentials (env vars or config.toml
    cloudinary_url); on a credential-less/dev run this returns ``None`` so the
    caller can fall back.
    """
    creds = _cloudinary_credentials(cfg)
    if creds is None:
        logger.debug("R-9: cloudinary credentials not configured; no public URL")
        return None

    cloud, api_key, api_secret = creds

    try:
        import cloudinary
        import cloudinary.uploader
    except Exception:  # pragma: no cover
        raise MediaHostError("cloudinary backend needs the `cloudinary` package")

    # Configure Cloudinary with the credentials
    cloudinary.config(
        cloud_name=cloud,
        api_key=api_key,
        api_secret=api_secret,
        secure=True,
    )

    # Upload using the Cloudinary SDK - handles all authentication properly
    try:
        result = cloudinary.uploader.upload(
            path,
            resource_type="video",
            folder="ig-reel-supervisor",
        )
    except Exception as exc:  # noqa: BLE001
        raise MediaHostError(f"cloudinary upload failed: {exc}")

    secure_url = result.get("secure_url") or result.get("url")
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
