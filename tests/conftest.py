# tests/conftest.py
import pytest
from pathlib import Path


@pytest.fixture
def tmp_output(tmp_path):
    """Provide a temporary output directory for test clips."""
    output = tmp_path / "output"
    output.mkdir()
    return output


@pytest.fixture
def sample_config():
    """Provide a minimal test configuration dict."""
    return {
        "gemini": {
            "model": "gemini-2.0-flash",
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
