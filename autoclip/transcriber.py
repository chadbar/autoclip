from pathlib import Path
from faster_whisper import WhisperModel


def format_srt_time(seconds: float) -> str:
    """Convert seconds to SRT timestamp HH:MM:SS,mmm."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def words_to_srt(segments, max_words: int = 5, pause_threshold: float = 0.3) -> str:
    """Convert word-level timestamps to natural-phrase SRT captions.

    Groups 3-5 words into phrases that follow natural speech rhythm,
    breaking at pauses and punctuation. Each phrase pops on/off.
    """
    all_words = []
    for seg in segments:
        if seg.words:
            all_words.extend(seg.words)

    if not all_words:
        return segments_to_srt(segments)

    lines = []
    idx = 1
    phrase = []

    for i, word in enumerate(all_words):
        phrase.append(word)
        text = word.word.strip()

        at_max = len(phrase) >= max_words
        ends_with_punct = text and text[-1] in ".,!?;:"
        has_pause = (
            i + 1 < len(all_words)
            and (all_words[i + 1].start - word.end) >= pause_threshold
        )
        at_min = len(phrase) >= 3
        is_last = i == len(all_words) - 1

        if is_last or at_max or (at_min and (ends_with_punct or has_pause)):
            start = phrase[0].start
            end = phrase[-1].end
            caption = "".join(w.word for w in phrase).strip()
            if caption:
                lines.append(str(idx))
                lines.append(f"{format_srt_time(start)} --> {format_srt_time(end)}")
                lines.append(f"<b>{caption}</b>")
                lines.append("")
                idx += 1
            phrase = []

    return "\n".join(lines)


def segments_to_srt(segments) -> str:
    """Convert transcription segments to SRT subtitle string (full sentences)."""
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

    srt_content = words_to_srt(segments, max_words=5, pause_threshold=0.3)

    Path(output_srt).parent.mkdir(parents=True, exist_ok=True)
    Path(output_srt).write_text(srt_content, encoding="utf-8")

    return output_srt
