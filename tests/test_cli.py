from pathlib import Path

from src.cli import main


def test_cli_generates_report(tmp_path):
    output_file = tmp_path / "cli_report.md"

    exit_code = main([
        "--destination", "Ooty",
        "--days", "2",
        "--budget", "2000",
        "--preferences", "nature", "lake",
        "--output", str(output_file),
    ])

    assert exit_code == 0
    assert output_file.exists()
    assert "WanderGen Planning Report: Ooty" in output_file.read_text(encoding="utf-8")


def test_cli_works_without_preferences(tmp_path):
    output_file = tmp_path / "no_preferences.md"

    exit_code = main([
        "--destination", "Unknown City",
        "--days", "1",
        "--budget", "1000",
        "--output", str(output_file),
    ])

    assert exit_code == 0
    assert output_file.exists()
