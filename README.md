# AutoClip

Automated video highlight extraction. Feed it a 10-15 min speaker video, get back the best clips ready for Descript/CapCut.

## What it does

1. Uploads your video to Gemini's multimodal AI
2. Finds the 3-4 most engaging, clip-worthy moments
3. Cuts them into individual video files with FFmpeg

## Install

```bash
pip install -e .
```

Requires:
- Python 3.10+
- FFmpeg installed and on PATH
- Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

## Setup

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your-key-here
```

## Usage

```bash
# Process a video - find highlights and cut clips
autoclip process video.mp4

# Specify number of clips and output directory
autoclip process video.mp4 --clips 5 --output ./clips

# Just analyze (show highlights without cutting)
autoclip analyze video.mp4

# Show version
autoclip version
```

## Output

```
output/
  clip_01.mp4
  clip_01_meta.json
  clip_02.mp4
  clip_02_meta.json
  ...
```

Each `_meta.json` contains why the clip was picked, timestamps, and engagement score.

## Workflow

1. `autoclip process video.mp4` - get clips
2. Import clips into Descript - add captions
3. Finish in CapCut - final styling

## Config

Create `autoclip.yaml` to customize:

```yaml
gemini:
  model: "gemini-2.5-flash"

clips:
  count: 4
  min_length_sec: 30
  max_length_sec: 90
  buffer_sec: 1.5
```
