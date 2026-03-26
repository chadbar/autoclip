# tests/test_integration.py
import json
import subprocess
from pathlib import Path
from unittest.mock import MagicMock, patch

from autoclip.cutter import cut_clip
from autoclip.models import Highlight, HighlightResponse
from autoclip.transcriber import segments_to_srt


def _create_test_video(path: Path, duration: float = 10.0):
    """Create a minimal test video with audio using FFmpeg."""
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", f"color=c=blue:s=320x240:d={duration}",
            "-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}",
            "-c:v", "libx264", "-c:a", "aac",
            "-shortest", str(path),
        ],
        capture_output=True,
        check=True,
    )


def test_full_pipeline_cut_and_transcribe(tmp_path):
    """Test that we can cut a clip from a video and generate an SRT file."""
    # Create a 10-second test video
    source = tmp_path / "source.mp4"
    _create_test_video(source, duration=10.0)

    # Define a highlight
    highlight = Highlight(
        start_time="00:02",
        end_time="00:07",
        title="Test moment",
        reason="Testing the pipeline",
        engagement_score=0.9,
    )

    output_dir = tmp_path / "output"
    output_dir.mkdir()

    # Cut the clip
    clip_path = str(output_dir / "clip_01.mp4")
    cut_clip(
        video_path=str(source),
        highlight=highlight,
        output_path=clip_path,
        buffer_sec=0.5,
    )

    assert Path(clip_path).exists()
    assert Path(clip_path).stat().st_size > 0

    # Write a mock SRT (since the test video has no real speech)
    class FakeSegment:
        def __init__(self, start, end, text):
            self.start = start
            self.end = end
            self.text = text

    segments = [FakeSegment(0.0, 3.0, "This is a test.")]
    srt_content = segments_to_srt(segments)
    srt_path = output_dir / "clip_01.srt"
    srt_path.write_text(srt_content, encoding="utf-8")

    assert srt_path.exists()
    assert "This is a test." in srt_path.read_text()

    # Write metadata
    meta = {
        "source_video": str(source),
        "highlight": highlight.model_dump(),
    }
    meta_path = output_dir / "clip_01_meta.json"
    meta_path.write_text(json.dumps(meta, indent=2))

    assert meta_path.exists()
    loaded = json.loads(meta_path.read_text())
    assert loaded["highlight"]["title"] == "Test moment"


def test_highlight_response_round_trip():
    """Test that HighlightResponse can serialize and deserialize."""
    response = HighlightResponse(
        highlights=[
            Highlight(
                start_time="01:30",
                end_time="02:15",
                title="Great moment",
                reason="Compelling delivery",
                engagement_score=0.95,
            ),
        ]
    )

    json_str = response.model_dump_json()
    parsed = HighlightResponse.model_validate_json(json_str)

    assert len(parsed.highlights) == 1
    assert parsed.highlights[0].start_seconds == 90.0
