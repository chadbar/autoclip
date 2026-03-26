from pathlib import Path
from faster_whisper import WhisperModel


def format_srt_time(seconds: float) -> str:
    """Convert seconds to SRT timestamp HH:MM:SS,mmm."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def segments_to_srt(segments) -> str:
    """Convert transcription segments to SRT subtitle string."""
    lines = []
    for i, seg in enumerate(segments, start=1):
        lines.append(str(i))
        lines.append(f"{format_srt_time(seg.start)} --> {format_srt_time(seg.end)}")
        lines.append(seg.text.strip())
        lines.append("")
    return "\n".join(lines)


def transcribe_clip(
    clip_path: str,
    output_srt: str,
    model_size: str = "base",
    language: str = "en",
) -> str:
    """Transcribe a video clip and write an SRT file."""
    print(f"Transcribing {clip_path} with Whisper ({model_size})...")

    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    segments, info = model.transcribe(
        clip_path,
        word_timestamps=True,
        language=language,
        vad_filter=True,
    )

    segments = list(segments)

    print(f"  Language: {info.language} (confidence: {info.language_probability:.2f})")
    print(f"  Segments: {len(segments)}")

    srt_content = segments_to_srt(segments)

    Path(output_srt).parent.mkdir(parents=True, exist_ok=True)
    Path(output_srt).write_text(srt_content, encoding="utf-8")

    return output_srt
