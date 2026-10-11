"""P-1c POC: probe the Pexels Audio API contract for FR-7.

Reads the Pexels key from config.toml [app] pexels_api_keys and the [proxy]
section (R-7 relay honored). Prints the response shape of

    GET https://api.pexels.com/audio/search?query=<mood>&per_page=2

so FR-7 can verify the `tracks[].id/url/duration` fields + licensing (plan
§4 C1 / Concern #8). Read-only: nothing is downloaded or persisted.

    uv run python -X utf8 -m supervisor.bgm_poc [mood]
"""

from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

import requests

from loguru import logger

REPO_ROOT = Path(__file__).resolve().parents[1]
AUDIO_SEARCH_URL = "https://api.pexels.com/audio/search"


def _config_toml() -> dict:
    path = REPO_ROOT / "config.toml"
    if not path.exists():
        return {}
    with open(path, "rb") as handle:
        try:
            return tomllib.load(handle)
        except tomllib.TOMLDecodeError as exc:
            logger.warning("config.toml could not be parsed: {}", exc)
            return {}


def _pexels_keys(cfg: dict) -> list[str]:
    raw = (cfg.get("app") or {}).get("pexels_api_keys") or []
    if isinstance(raw, str):
        raw = [raw]
    return [k.strip() for k in raw if str(k).strip()]


def _proxies(cfg: dict) -> dict | None:
    proxy = cfg.get("proxy") or {}
    out = {}
    if proxy.get("http"):
        out["http"] = str(proxy["http"])
    if proxy.get("https"):
        out["https"] = str(proxy["https"])
    return out or None


def main() -> int:
    mood = sys.argv[1] if len(sys.argv) > 1 else "calm"
    cfg = _config_toml()
    keys = _pexels_keys(cfg)
    proxies = _proxies(cfg)
    print(f"Pexels Audio POC: mood={mood!r} keys={len(keys)} proxy={'yes' if proxies else 'no'}")
    if not keys:
        print("FAIL: no pexels_api_keys in config.toml [app]; P-1c cannot verify auth/licensing")
        return 1

    for key in keys:
        try:
            resp = requests.get(
                AUDIO_SEARCH_URL,
                params={"query": mood, "per_page": 2},
                headers={"Authorization": key},
                proxies=proxies,
                verify=True,
                timeout=(30, 60),
            )
        except requests.RequestException as exc:
            print(f"network error: {exc}")
            return 1
        print(f"status: {resp.status_code}")
        if resp.status_code != 200:
            body = resp.text[:400].replace("\n", " ")
            print(f"body: {body}")
            continue
        data = resp.json()
        print(f"top-level keys: {sorted(data.keys()) if isinstance(data, dict) else type(data)}")
        tracks = data.get("tracks") if isinstance(data, dict) else None
        if not isinstance(tracks, list) or not tracks:
            print("no 'tracks' list in response; raw body head:")
            print(json.dumps(data, ensure_ascii=False)[:800])
            return 1
        for i, track in enumerate(tracks):
            print(f"\ntrack[{i}] fields: {sorted(track.keys()) if isinstance(track, dict) else type(track)}")
            print(json.dumps(track, ensure_ascii=False, indent=2)[:1500])
        print("\nP-1c PASS: tracks[] with per-track fields shown above")
        return 0
    print("all keys rejected (401/403)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
