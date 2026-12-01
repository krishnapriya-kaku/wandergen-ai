from pydantic import BaseModel, Field, model_validator
from typing import Optional


class TripRequest(BaseModel):
    destination: str = Field(min_length=1)
    days: int = Field(gt=0, le=30)
    total_budget: float = Field(gt=0)
    travelers: int = Field(default=1, gt=0)
    currency: str = "INR"
    preferences: list[str] = Field(default_factory=list)
    daily_start_time: str = "09:00"
    daily_end_time: str = "21:00"

    @model_validator(mode="after")
    def validate_schedule(self):
        if self.daily_start_time >= self.daily_end_time:
            raise ValueError("Daily start time must be earlier than end time")
        return self


class Attraction(BaseModel):
    attraction_id: str
    name: str
    destination: str
    category: str
    estimated_cost: float = Field(default=0, ge=0)
    duration_hours: float = Field(gt=0)
    rating: Optional[float] = Field(default=None, ge=0, le=5)
    tags: list[str] = Field(default_factory=list)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)


class ItineraryActivity(BaseModel):
    attraction_id: str
    name: str
    day: int = Field(gt=0)
    start_time: str
    end_time: str
    estimated_cost: float = Field(default=0, ge=0)
    category: str
