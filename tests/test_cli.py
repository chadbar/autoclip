# tests/test_cli.py
from typer.testing import CliRunner
from autoclip.cli import app

runner = CliRunner()


def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "autoclip" in result.output.lower() or "process" in result.output.lower()


def test_cli_process_missing_file():
    result = runner.invoke(app, ["process", "nonexistent.mp4"])
    assert result.exit_code != 0
