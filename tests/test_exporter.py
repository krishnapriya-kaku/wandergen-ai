from pathlib import Path
from src.exporter import export_report


def test_export_report_creates_markdown_file(tmp_path):
    report = "# WanderGen Report\n\nTrip to Ooty."
    output_file = tmp_path / "report.md"

    result = export_report(report, output_file)

    assert output_file.exists()
    assert result == output_file
    assert output_file.read_text(encoding="utf-8") == report


def test_export_report_creates_missing_directories(tmp_path):
    report = "# Test Report"
    output_file = tmp_path / "reports" / "nested" / "report.md"

    export_report(report, output_file)

    assert output_file.exists()
    assert output_file.read_text(encoding="utf-8") == report


def test_export_report_preserves_unicode(tmp_path):
    report = "# Ooty Report\n\nNature, lakes and beautiful views."
    output_file = tmp_path / "unicode_report.md"

    export_report(report, output_file)

    assert output_file.read_text(encoding="utf-8") == report
