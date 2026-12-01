from dataclasses import dataclass, field
from typing import Any


@dataclass
class DecisionEvent:
    event_type: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class PlanningDecisionLog:
    events: list[DecisionEvent] = field(default_factory=list)

    def record(
        self,
        event_type: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.events.append(
            DecisionEvent(
                event_type=event_type,
                message=message,
                details=details or {},
            )
        )

    def to_dict(self) -> list[dict[str, Any]]:
        return [
            {
                "event_type": event.event_type,
                "message": event.message,
                "details": event.details,
            }
            for event in self.events
        ]

    def __len__(self) -> int:
        return len(self.events)
