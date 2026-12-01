from src.models import TripRequest
from src.workflow import run_planning_workflow


def test_workflow_generates_and_exports_report(tmp_path):
    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=2000,
        preferences=["nature", "lake"],
    )

    output_file = tmp_path / "reports" / "ooty_trip.md"

    result = run_planning_workflow(request, output_file)

    assert output_file.exists()
    assert result.export_path == output_file
    assert len(result.activities) > 0
    assert result.metrics["constraint_violations"] == 0
    assert "WanderGen Planning Report: Ooty" in result.report
    assert output_file.read_text(encoding="utf-8") == result.report
    assert len(result.decision_log) > 0


def test_workflow_handles_unknown_destination(tmp_path):
    request = TripRequest(
        destination="Unknown City",
        days=2,
        total_budget=1000,
        preferences=["nature"],
    )

    output_file = tmp_path / "unknown.md"

    result = run_planning_workflow(request, output_file)

    assert output_file.exists()
    assert result.activities == []
    assert result.metrics["total_attractions"] == 0
    assert "No activities scheduled." in result.report
