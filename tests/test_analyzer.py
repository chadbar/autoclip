import json
from unittest.mock import MagicMock, patch
from autoclip.analyzer import analyze_video
from autoclip.models import HighlightResponse


MOCK_GEMINI_RESPONSE = json.dumps({
    "highlights": [
        {
            "start_time": "01:30",
            "end_time": "02:15",
            "title": "The power of focus",
            "reason": "Speaker shares a compelling personal story",
            "engagement_score": 0.95,
        },
        {
            "start_time": "05:10",
            "end_time": "06:00",
            "title": "Redefining success",
            "reason": "Key insight delivered with high energy",
            "engagement_score": 0.88,
        },
    ]
})


@patch("autoclip.analyzer.genai")
def test_analyze_video_returns_highlights(mock_genai):
    # Mock the client and its methods
    mock_client = MagicMock()
    mock_genai.Client.return_value = mock_client

    # Mock file upload
    mock_file = MagicMock()
    mock_file.state.name = "ACTIVE"
    mock_client.files.upload.return_value = mock_file

    # Mock generate_content
    mock_response = MagicMock()
    mock_response.text = MOCK_GEMINI_RESPONSE
    mock_client.models.generate_content.return_value = mock_response

    config = {
        "gemini": {"model": "gemini-2.0-flash", "api_key_env": "GEMINI_API_KEY"},
        "clips": {"count": 4, "min_length_sec": 30, "max_length_sec": 90, "buffer_sec": 1.5},
    }

    result = analyze_video("fake_video.mp4", config, api_key="test-key")

    assert len(result.highlights) == 2
    assert result.highlights[0].title == "The power of focus"
    assert result.highlights[0].start_seconds == 90.0
    assert result.highlights[1].engagement_score == 0.88

    # Verify Gemini was called with video file + prompt
    mock_client.models.generate_content.assert_called_once()
    call_kwargs = mock_client.models.generate_content.call_args
    assert call_kwargs.kwargs["model"] == "gemini-2.0-flash"


@patch("autoclip.analyzer.genai")
def test_analyze_video_waits_for_processing(mock_genai):
    mock_client = MagicMock()
    mock_genai.Client.return_value = mock_client

    # File starts as PROCESSING, then becomes ACTIVE
    mock_file_processing = MagicMock()
    mock_file_processing.state.name = "PROCESSING"
    mock_file_processing.name = "files/abc123"

    mock_file_active = MagicMock()
    mock_file_active.state.name = "ACTIVE"

    mock_client.files.upload.return_value = mock_file_processing
    mock_client.files.get.return_value = mock_file_active

    mock_response = MagicMock()
    mock_response.text = MOCK_GEMINI_RESPONSE
    mock_client.models.generate_content.return_value = mock_response

    config = {
        "gemini": {"model": "gemini-2.0-flash", "api_key_env": "GEMINI_API_KEY"},
        "clips": {"count": 4, "min_length_sec": 30, "max_length_sec": 90, "buffer_sec": 1.5},
    }

    result = analyze_video("fake_video.mp4", config, api_key="test-key")

    assert len(result.highlights) == 2
    mock_client.files.get.assert_called_once_with(name="files/abc123")
