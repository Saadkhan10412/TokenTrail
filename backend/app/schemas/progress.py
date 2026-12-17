from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ActivityDay(BaseModel):
    date: date
    count: int


class TopicActivity(BaseModel):
    name: str
    explored_count: int


class RecentExploration(BaseModel):
    content_type: str
    content_id: UUID
    title: str
    category: str | None
    explored_at: datetime
    url: str | None


class ProgressStats(BaseModel):
    active_days: int
    articles_explored: int
    snippets_explored: int


class ProgressResponse(BaseModel):
    timezone: str
    streak: int
    activity: list[ActivityDay]
    topics: list[TopicActivity]
    recently_explored: list[RecentExploration]
    stats: ProgressStats

    model_config = ConfigDict(from_attributes=True)
