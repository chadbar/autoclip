# autoclip/config.py
from pathlib import Path
import yaml

DEFAULTS = {
    "gemini": {
        "model": "gemini-2.5-flash",
        "api_key_env": "GEMINI_API_KEY",
    },
    "clips": {
        "count": 4,
        "min_length_sec": 30,
        "max_length_sec": 90,
        "buffer_sec": 1.5,
    },
    "transcription": {
        "engine": "faster-whisper",
        "model": "base",
        "language": "en",
    },
    "output": {
        "format": "mp4",
        "subtitle_format": "srt",
        "video_codec": "h264",
        "resolution": "1080p",
    },
}


def _deep_merge(base: dict, override: dict) -> dict:
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def load_config(path: Path | None) -> dict:
    """Load config from YAML file, falling back to defaults."""
    if path and Path(path).exists():
        with open(path) as f:
            user_config = yaml.safe_load(f) or {}
        return _deep_merge(DEFAULTS, user_config)
    return DEFAULTS.copy()
