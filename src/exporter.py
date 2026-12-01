from pathlib import Path


def export_report(
    report: str,
    filepath: str | Path,
) -> Path:
    output_path = Path(filepath)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")

    return output_path
