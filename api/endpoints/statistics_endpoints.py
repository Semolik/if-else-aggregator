from datetime import date
from fastapi import APIRouter, Depends, Query

from schemas.statistics import RegistrationsDay, Statistics, CounterpartyStatsDay
from core.users_controller import current_moderator
from db.session import get_async_session
from cruds.stats_crud import StatsCRUD

api_router = APIRouter(
    prefix="/statistics", tags=["statistics"], dependencies=[Depends(current_moderator)])


@api_router.get("", response_model=Statistics)
async def get_users_statistics(
    session=Depends(get_async_session),

):
    return await StatsCRUD(session).get_statistics()


@api_router.get("/period", response_model=list[CounterpartyStatsDay])
async def get_counterparty_statistics(
    start_date: date = Query(...),
    end_date: date = Query(...),
    session=Depends(get_async_session),
):

    return await StatsCRUD(session).get_counterparty_stats_by_period(start_date, end_date)


@api_router.get("/period/min-date", response_model=date)
async def get_min_date(
    session=Depends(get_async_session),
):
    return await StatsCRUD(session).get_counterparties_stats_min_date()


@api_router.get("/registrations/period", response_model=list[RegistrationsDay])
async def get_registrations_statistics(
    start_date: date = Query(...),
    end_date: date = Query(...),
    session=Depends(get_async_session),
):
    return await StatsCRUD(session).get_registrations_stats_by_period(start_date, end_date)


@api_router.get("/registrations/period/min-date", response_model=date)
async def get_registrations_min_date(
    session=Depends(get_async_session),
):
    return await StatsCRUD(session).get_registrations_stats_min_date()

# @api_router.get("/users/period", response_model=list[UsersStatsDay])
