from datetime import datetime, timedelta

from src.models import TripRequest, ItineraryActivity
from src.distance import haversine_distance_km
from src.route_optimizer import optimize_route_order
from src.geographic_clustering import cluster_attractions_by_day


def allocate_across_days(
    request: TripRequest,
    ranked_attractions: list,
    decision_log=None,
) -> list[ItineraryActivity]:

    daily_start = datetime.strptime(request.daily_start_time, "%H:%M")
    daily_end = datetime.strptime(request.daily_end_time, "%H:%M")

    daily_capacity = (
        daily_end - daily_start
    ).total_seconds() / 3600

    daily_schedules = {day: [] for day in range(1, request.days + 1)}
    daily_occupied_hours = {day: 0.0 for day in range(1, request.days + 1)}

    selected_ids = set()

    # Pre-cluster ranked attractions geographically by trip day.
    cluster_groups = cluster_attractions_by_day(
        [item[0] for item in ranked_attractions],
        request.days,
    )

    preferred_day_by_id = {
        attraction.attraction_id: day
        for day, group in enumerate(cluster_groups, start=1)
        for attraction in group
    }

    for attraction, score_breakdown in ranked_attractions:
        attraction_id = attraction.attraction_id
        duration = attraction.duration_hours

        if attraction_id in selected_ids:
            if decision_log is not None:
                decision_log.record(
                    "skipped_duplicate",
                    f"Skipped {attraction.name}: duplicate attraction.",
                    {"attraction_id": attraction_id, "reason": "duplicate"},
                )
            continue

        if duration > daily_capacity:
            if decision_log is not None:
                decision_log.record(
                    "skipped_duration",
                    f"Skipped {attraction.name}: duration exceeds daily capacity.",
                    {
                        "attraction_id": attraction_id,
                        "duration_hours": duration,
                        "daily_capacity_hours": daily_capacity,
                        "reason": "duration_exceeds_daily_capacity",
                    },
                )
            continue

        available_days = []

        for day in range(1, request.days + 1):
            break_time = 0.5 if daily_schedules[day] else 0.0
            required_time = duration + break_time

            if daily_occupied_hours[day] + required_time <= daily_capacity:
                available_days.append(day)

        if not available_days:
            if decision_log is not None:
                decision_log.record(
                    "skipped_capacity",
                    f"Skipped {attraction.name}: no day has sufficient remaining capacity.",
                    {
                        "attraction_id": attraction_id,
                        "duration_hours": duration,
                        "daily_capacity_hours": daily_capacity,
                        "occupied_hours_by_day": dict(daily_occupied_hours),
                        "reason": "no_feasible_day",
                    },
                )
            continue

        preferred_day = preferred_day_by_id.get(attraction_id)

        # Prefer the attraction's geographic cluster day when feasible.
        if preferred_day in available_days:
            target_day = preferred_day
        else:
            target_day = None
            best_key = None

            # Fallback: proximity and capacity-based assignment.
            for day in available_days:
                schedule = daily_schedules[day]
                occupied = daily_occupied_hours[day]

                distance = None

                if schedule:
                    last_attraction = schedule[-1]

                    distance = haversine_distance_km(
                        getattr(last_attraction, "latitude", None),
                        getattr(last_attraction, "longitude", None),
                        getattr(attraction, "latitude", None),
                        getattr(attraction, "longitude", None),
                    )

                if distance is not None:
                    key = (0, distance, occupied, day)
                else:
                    key = (1, occupied, 0, day)

                if best_key is None or key < best_key:
                    best_key = key
                    target_day = day

        distance_used = bool(daily_schedules[target_day])

        break_time = 0.5 if daily_schedules[target_day] else 0.0
        occupied_before = daily_occupied_hours[target_day]

        previous_attraction = (
            daily_schedules[target_day][-1]
            if daily_schedules[target_day]
            else None
        )

        distance_km = None

        if previous_attraction is not None:
            distance_km = haversine_distance_km(
                getattr(previous_attraction, "latitude", None),
                getattr(previous_attraction, "longitude", None),
                getattr(attraction, "latitude", None),
                getattr(attraction, "longitude", None),
            )

        daily_schedules[target_day].append(attraction)
        daily_occupied_hours[target_day] += duration + break_time
        selected_ids.add(attraction_id)

        if decision_log is not None:
            decision_log.record(
                "selected",
                f"Selected {attraction.name} for Day {target_day}.",
                {
                    "attraction_id": attraction_id,
                    "day": target_day,
                    "duration_hours": duration,
                    "break_hours": break_time,
                    "occupied_hours_before": occupied_before,
                    "occupied_hours_after": daily_occupied_hours[target_day],
                    "distance_from_previous_km": distance_km,
                    "distance_aware_assignment": distance_used,
                    "score": getattr(score_breakdown, "total_score", None),
                },
            )

    activities = []

    for day, attractions in daily_schedules.items():
        attractions = optimize_route_order(attractions)
        current_time = daily_start

        for index, attraction in enumerate(attractions):
            end_time = current_time + timedelta(
                hours=attraction.duration_hours
            )

            activities.append(
                ItineraryActivity(
                    attraction_id=attraction.attraction_id,
                    name=attraction.name,
                    day=day,
                    start_time=current_time.strftime("%H:%M"),
                    end_time=end_time.strftime("%H:%M"),
                    estimated_cost=attraction.estimated_cost,
                    category=attraction.category,
                )
            )

            if index < len(attractions) - 1:
                current_time = end_time + timedelta(minutes=30)
            else:
                current_time = end_time

    return activities
