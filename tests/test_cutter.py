# tests/test_cutter.py
import subprocess
from pathlib import Path
from autoclip.cutter import cut_clip, _build_ffmpeg_command
from autoclip.models import Highlight


def _create_test_video(path: Path, duration: float = 10.0):
    """Create a minimal test video using FFmpeg."""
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


def test_build_ffmpeg_command():
    cmd = _build_ffmpeg_command(
        input_path="video.mp4",
        output_path="clip.mp4",
        start_sec=90.0,
        end_sec=150.0,
    )
    assert "ffmpeg" in cmd[0]
    assert "-ss" in cmd
    assert "-to" in cmd
    assert "video.mp4" in cmd
    assert "clip.mp4" in cmd


def test_cut_clip_creates_file(tmp_path):
    source = tmp_path / "source.mp4"
    _create_test_video(source, duration=10.0)

    highlight = Highlight(
        start_time="00:02",
        end_time="00:07",
        title="Test clip",
        reason="Testing",
        engagement_score=0.9,
    )

    output_dir = tmp_path / "output"
    output_dir.mkdir()

    result_path = cut_clip(
        video_path=str(source),
        highlight=highlight,
        output_path=str(output_dir / "clip_01.mp4"),
        buffer_sec=0.5,
    )

    assert Path(result_path).exists()
    assert Path(result_path).stat().st_size > 0
