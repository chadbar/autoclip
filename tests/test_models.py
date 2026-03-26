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
