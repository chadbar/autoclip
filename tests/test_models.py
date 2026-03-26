# tests/test_models.py
from autoclip.models import Highlight, ClipResult


def test_highlight_from_gemini_response():
    h = Highlight(
        start_time="02:15",
        end_time="03:02",
        title="Key insight about leadership",
        reason="Speaker delivers powerful statement with high energy",
        engagement_score=0.92,
    )
    assert h.start_seconds == 135.0
    assert h.end_seconds == 182.0
    assert h.duration_seconds == 47.0


def test_highlight_with_hours():
    h = Highlight(
        start_time="01:02:15",
        end_time="01:03:02",
        title="Late moment",
        reason="Good point",
        engagement_score=0.8,
    )
    assert h.start_seconds == 3735.0
    assert h.end_seconds == 3782.0


def test_clip_result():
    cr = ClipResult(
        index=1,
        video_path="output/clip_01.mp4",
        srt_path="output/clip_01.srt",
        meta_path="output/clip_01_meta.json",
        highlight=Highlight(
            start_time="02:15",
            end_time="03:02",
            title="Key insight",
            reason="High energy moment",
            engagement_score=0.92,
        ),
    )
    assert cr.index == 1
    assert cr.video_path == "output/clip_01.mp4"


from autoclip.config import load_config


def test_load_config_from_file(tmp_path):
    config_file = tmp_path / "autoclip.yaml"
    config_file.write_text(
        "gemini:\n"
        "  model: gemini-2.0-flash\n"
        "  api_key_env: GEMINI_API_KEY\n"
        "clips:\n"
        "  count: 3\n"
        "  min_length_sec: 20\n"
        "  max_length_sec: 60\n"
        "  buffer_sec: 2.0\n"
        "transcription:\n"
        "  engine: faster-whisper\n"
        "  model: base\n"
        "  language: en\n"
        "output:\n"
        "  format: mp4\n"
        "  subtitle_format: srt\n"
        "  video_codec: h264\n"
        "  resolution: 1080p\n"
    )
    cfg = load_config(config_file)
    assert cfg["clips"]["count"] == 3
    assert cfg["clips"]["buffer_sec"] == 2.0


def test_load_config_defaults():
    cfg = load_config(None)
    assert cfg["clips"]["count"] == 4
    assert cfg["transcription"]["engine"] == "faster-whisper"
