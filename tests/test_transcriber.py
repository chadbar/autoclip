from autoclip.transcriber import format_srt_time, segments_to_srt, transcribe_clip


def test_format_srt_time_seconds():
    assert format_srt_time(0.0) == "00:00:00,000"
    assert format_srt_time(1.5) == "00:00:01,500"
    assert format_srt_time(61.25) == "00:01:01,250"
    assert format_srt_time(3661.999) == "01:01:01,999"


def test_segments_to_srt():
    # Fake segment objects with .start, .end, .text attributes
    class FakeSegment:
        def __init__(self, start, end, text):
            self.start = start
            self.end = end
            self.text = text

    segments = [
        FakeSegment(0.0, 2.5, " Hello everyone."),
        FakeSegment(2.5, 5.1, " Welcome to the talk."),
    ]

    srt = segments_to_srt(segments)

    assert "1\n" in srt
    assert "00:00:00,000 --> 00:00:02,500" in srt
    assert "Hello everyone." in srt
    assert "2\n" in srt
    assert "00:00:02,500 --> 00:00:05,100" in srt
    assert "Welcome to the talk." in srt
