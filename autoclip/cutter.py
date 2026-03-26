# autoclip/cutter.py
import subprocess
from pathlib import Path
from autoclip.models import Highlight


def _build_ffmpeg_command(
    input_path: str,
    output_path: str,
    start_sec: float,
    end_sec: float,
) -> list[str]:
    """Build the FFmpeg command for trimming a video clip."""
    return [
        "ffmpeg", "-y",
        "-ss", f"{start_sec:.3f}",
        "-to", f"{end_sec:.3f}",
        "-i", input_path,
        "-c:v", "libx264",
        "-c:a", "aac",
        "-preset", "fast",
        "-crf", "18",
        output_path,
    ]


def cut_clip(
    video_path: str,
    highlight: Highlight,
    output_path: str,
    buffer_sec: float = 1.5,
) -> str:
    """Cut a clip from the source video at the highlight timestamps."""
    start = max(0, highlight.start_seconds - buffer_sec)
    end = highlight.end_seconds + buffer_sec

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    cmd = _build_ffmpeg_command(video_path, output_path, start, end)

    print(f"Cutting clip: {highlight.start_time} -> {highlight.end_time} ({highlight.title})")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(
            f"FFmpeg failed for {output_path}:\n{result.stderr}"
        )

    return output_path
