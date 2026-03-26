# autoclip/models.py
from pydantic import BaseModel, computed_field


def _parse_timestamp(ts: str) -> float:
    """Parse MM:SS or HH:MM:SS to seconds."""
    parts = ts.split(":")
    if len(parts) == 2:
        m, s = parts
        return int(m) * 60 + float(s)
    elif len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + float(s)
    raise ValueError(f"Invalid timestamp: {ts}")


class Highlight(BaseModel):
    """A highlight moment identified by Gemini."""
    start_time: str
    end_time: str
    title: str
    reason: str
    engagement_score: float

    @computed_field
    @property
    def start_seconds(self) -> float:
        return _parse_timestamp(self.start_time)

    @computed_field
    @property
    def end_seconds(self) -> float:
        return _parse_timestamp(self.end_time)

    @computed_field
    @property
    def duration_seconds(self) -> float:
        return self.end_seconds - self.start_seconds


class HighlightResponse(BaseModel):
    """Structured response from Gemini."""
    highlights: list[Highlight]


class ClipResult(BaseModel):
    """Result of cutting and transcribing a single clip."""
    index: int
    video_path: str
    srt_path: str
    meta_path: str
    highlight: Highlight
