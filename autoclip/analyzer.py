import time
from pathlib import Path
from google import genai
from autoclip.models import HighlightResponse


HIGHLIGHT_PROMPT_TEMPLATE = """Analyze this conference/speaker video and identify the {count} most engaging,
clip-worthy moments that would work well as short social media clips.

For each moment, find segments that are {min_length}-{max_length} seconds long.

Look for:
- Strong opening statements or hooks
- Key insights or "aha moments"
- Emotionally charged delivery
- Quotable one-liners or soundbites
- Moments with clear narrative arc (setup → punchline/insight)
- High speaker energy or emphasis

Return a JSON object with a "highlights" array. Each highlight must have:
- "start_time": timestamp as "MM:SS" or "HH:MM:SS"
- "end_time": timestamp as "MM:SS" or "HH:MM:SS"
- "title": a short, engaging title for this clip
- "reason": why this moment is clip-worthy
- "engagement_score": 0.0 to 1.0 rating of how engaging this moment is

Order highlights by engagement_score, highest first."""


def _build_prompt(config: dict) -> str:
    clips_cfg = config["clips"]
    return HIGHLIGHT_PROMPT_TEMPLATE.format(
        count=clips_cfg["count"],
        min_length=clips_cfg["min_length_sec"],
        max_length=clips_cfg["max_length_sec"],
    )


def analyze_video(
    video_path: str,
    config: dict,
    api_key: str,
) -> HighlightResponse:
    """Upload video to Gemini and get highlight timestamps."""
    client = genai.Client(api_key=api_key)
    model = config["gemini"]["model"]

    # Upload the video file
    print(f"Uploading {video_path} to Gemini...")
    video_file = client.files.upload(file=video_path)

    # Wait for processing
    while video_file.state.name == "PROCESSING":
        print("  Processing video... waiting 5s")
        time.sleep(5)
        video_file = client.files.get(name=video_file.name)

    if video_file.state.name == "FAILED":
        raise RuntimeError(f"Gemini video processing failed for {video_path}")

    print(f"Video ready. Analyzing with {model}...")

    # Send video + prompt to Gemini
    prompt = _build_prompt(config)
    response = client.models.generate_content(
        model=model,
        contents=[video_file, prompt],
        config={
            "response_mime_type": "application/json",
            "response_schema": HighlightResponse,
        },
    )

    result = HighlightResponse.model_validate_json(response.text)

    # Clean up uploaded file
    try:
        client.files.delete(name=video_file.name)
    except Exception:
        pass  # non-critical cleanup

    print(f"Found {len(result.highlights)} highlights.")
    return result
