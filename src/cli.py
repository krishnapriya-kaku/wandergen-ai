import argparse
from pathlib import Path

from src.models import TripRequest
from src.workflow import run_planning_workflow


def build_parser():
    parser = argparse.ArgumentParser(
        description="WanderGen - Intelligent, Constraint-Aware Travel Planning Agent"
    )

    parser.add_argument("--destination", required=True, help="Trip destination")
    parser.add_argument("--days", type=int, required=True, help="Number of trip days")
    parser.add_argument("--budget", type=float, required=True, help="Total budget in INR")
    parser.add_argument(
        "--preferences",
        nargs="*",
        default=[],
        help="Travel preferences, such as nature lake adventure",
    )
    parser.add_argument(
        "--travelers",
        type=int,
        default=1,
        help="Number of travelers (default: 1)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Optional path for the Markdown report",
    )

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    request = TripRequest(
        destination=args.destination,
        days=args.days,
        total_budget=args.budget,
        travelers=args.travelers,
        preferences=args.preferences,
    )

    if args.output:
        output_path = Path(args.output)
    else:
        destination_slug = "".join(
            character.lower() if character.isalnum() else "_"
            for character in args.destination
        ).strip("_")
        output_path = Path("reports") / f"{destination_slug}_planning_report.md"

    result = run_planning_workflow(request, output_path)

    print("\nWanderGen planning completed.")
    print(f"Destination: {request.destination}")
    print(f"Activities planned: {len(result.activities)}")
    print(f"Report saved to: {result.export_path}")
    print("\nEvaluation metrics:")
    for key, value in result.metrics.items():
        print(f"  {key}: {value}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
