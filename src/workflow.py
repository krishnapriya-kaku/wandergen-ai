from dataclasses import dataclass
from pathlib import Path

from src.models import TripRequest, ItineraryActivity
from src.planner import generate_itinerary
from src.report import generate_planning_report
from src.exporter import export_report
from src.evaluation import evaluate_itinerary
from src.decision_log import PlanningDecisionLog


@dataclass
class WorkflowResult:
    activities: list[ItineraryActivity]
    report: str
    metrics: dict
    decision_log: PlanningDecisionLog
    export_path: Path


def run_planning_workflow(
    request: TripRequest,
    export_path: str | Path,
) -> WorkflowResult:
    decision_log = PlanningDecisionLog()

    activities = generate_itinerary(
        request,
        decision_log=decision_log,
    )

    metrics = evaluate_itinerary(request, activities)

    report = generate_planning_report(
        request,
        activities,
        decision_log=decision_log,
    )

    saved_path = export_report(report, export_path)

    decision_log.record(
        "export",
        f"Report exported to {saved_path}.",
        {"filepath": str(saved_path)},
    )

    return WorkflowResult(
        activities=activities,
        report=report,
        metrics=metrics,
        decision_log=decision_log,
        export_path=saved_path,
    )
