import uuid
from pydantic import BaseModel
from datetime import date


class Statistics(BaseModel):
    total_moderators: int
    total_admins: int

    users_from_email: int
    users_from_social: int

    total_legal_entities: int
    total_individual_entrepreneurs: int
    total_tags: int
    total_categories: int
    total_spheres: int

    class Config:
        from_attributes = True


class CounterpartyStats(BaseModel):
    reviews_count: int
    notifications_subscriptions_count: int
    favorites_count: int
    events_count: int
    rating: float

    class Config:
        from_attributes = True


class CounterpartyStatsDay(BaseModel):
    date: date
    events_views_count: int
    events_favorites_count: int
    notifications_subscriptions_count: int
    counterparty_favorites_count: int
    counterparty_views_count: int
    reviews_count: int

    class Config:
        from_attributes = True


class RegistrationsDay(BaseModel):
    date: date
    registrations_count: int
    accepted_registrations_count: int
    rejected_registrations_count: int

    class Config:
        from_attributes = True


class UsersStatsDay(BaseModel):
    date: date

    registered_from_email: int
    registered_from_social: int

    fingerprint_bans_count: int
    user_bans_count: int
    failed_login_attempts: int


class CityStats(BaseModel):
    city_id: uuid.UUID
    city_name: str
    online_events_count: int
    offline_events_count: int
    total_events_count: int
