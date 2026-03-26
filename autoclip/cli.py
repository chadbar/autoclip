# autoclip/cli.py
import json
import os
from pathlib import Path
from typing import Optional

import typer

from autoclip import __version__
from autoclip.analyzer import analyze_video
from autoclip.config import load_config
from autoclip.cutter import cut_clip
from autoclip.transcriber import transcribe_clip

app = typer.Typer(name="autoclip", help="Automated video highlight extraction.")


@app.command()
def process(
    video: str = typer.Argument(help="Path to the source video file"),
    clips: Optional[int] = typer.Option(None, "--clips", "-n", help="Number of highlights to find"),
    min_length: Optional[int] = typer.Option(None, "--min-length", help="Minimum clip length in seconds"),
    max_length: Optional[int] = typer.Option(None, "--max-length", help="Maximum clip length in seconds"),
    output: str = typer.Option("./output", "--output", "-o", help="Output directory"),
    config_file: Optional[str] = typer.Option(None, "--config", "-c", help="Path to config YAML"),
):
    """Process a video: find highlights, cut clips, and generate transcripts."""
    video_path = Path(video)
    if not video_path.exists():
        typer.echo(f"Error: Video file not found: {video}", err=True)
        raise typer.Exit(code=1)

    # Load config
    cfg = load_config(Path(config_file) if config_file else None)

    # Apply CLI overrides
    if clips is not None:
        cfg["clips"]["count"] = clips
    if min_length is not None:
        cfg["clips"]["min_length_sec"] = min_length
    if max_length is not None:
        cfg["clips"]["max_length_sec"] = max_length

    # Get Gemini API key
    api_key = os.environ.get(cfg["gemini"]["api_key_env"])
    if not api_key:
        typer.echo(
            f"Error: Set {cfg['gemini']['api_key_env']} environment variable.",
            err=True,
        )
        raise typer.Exit(code=1)

    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Stage 1: Find highlights
    typer.echo(f"\n=== Stage 1: Finding highlights in {video_path.name} ===\n")
    highlights = analyze_video(str(video_path), cfg, api_key=api_key)

    typer.echo(f"\nFound {len(highlights.highlights)} highlights:\n")
    for i, h in enumerate(highlights.highlights, 1):
        typer.echo(f"  {i}. [{h.start_time} -> {h.end_time}] {h.title} (score: {h.engagement_score})")

    # Stage 2: Cut clips and transcribe
    typer.echo(f"\n=== Stage 2: Cutting clips and generating transcripts ===\n")

    results = []
    for i, h in enumerate(highlights.highlights, 1):
        clip_name = f"clip_{i:02d}"
        clip_video = str(output_dir / f"{clip_name}.mp4")
        clip_srt = str(output_dir / f"{clip_name}.srt")
        clip_meta = str(output_dir / f"{clip_name}_meta.json")

        # Cut the clip
        cut_clip(
            video_path=str(video_path),
            highlight=h,
            output_path=clip_video,
            buffer_sec=cfg["clips"]["buffer_sec"],
        )

        # Transcribe
        transcribe_clip(
            clip_path=clip_video,
            output_srt=clip_srt,
            model_size=cfg["transcription"]["model"],
            language=cfg["transcription"]["language"],
        )

        # Write metadata
        meta = {
            "source_video": str(video_path),
            "highlight": h.model_dump(),
            "clip_video": clip_video,
            "clip_srt": clip_srt,
        }
        Path(clip_meta).write_text(json.dumps(meta, indent=2), encoding="utf-8")

        results.append(clip_name)
        typer.echo(f"  \u2713 {clip_name}: {h.title}")

    typer.echo(f"\n=== Done! {len(results)} clips saved to {output_dir} ===")
    typer.echo("Import the .mp4 + .srt files into CapCut to add styled captions.")


@app.command()
def analyze(
    video: str = typer.Argument(help="Path to the source video file"),
    config_file: Optional[str] = typer.Option(None, "--config", "-c"),
    clips: Optional[int] = typer.Option(None, "--clips", "-n"),
):
    """Analyze a video and show highlights without cutting."""
    video_path = Path(video)
    if not video_path.exists():
        typer.echo(f"Error: Video file not found: {video}", err=True)
        raise typer.Exit(code=1)

    cfg = load_config(Path(config_file) if config_file else None)
    if clips is not None:
        cfg["clips"]["count"] = clips

    api_key = os.environ.get(cfg["gemini"]["api_key_env"])
    if not api_key:
        typer.echo(f"Error: Set {cfg['gemini']['api_key_env']} environment variable.", err=True)
        raise typer.Exit(code=1)

    highlights = analyze_video(str(video_path), cfg, api_key=api_key)

    typer.echo(f"\nFound {len(highlights.highlights)} highlights:\n")
    for i, h in enumerate(highlights.highlights, 1):
        typer.echo(f"{i}. [{h.start_time} -> {h.end_time}] {h.title}")
        typer.echo(f"   Score: {h.engagement_score}  |  Duration: {h.duration_seconds:.0f}s")
        typer.echo(f"   Reason: {h.reason}\n")


@app.command()
def version():
    """Show the version."""
    typer.echo(f"autoclip {__version__}")


if __name__ == "__main__":
    app()
