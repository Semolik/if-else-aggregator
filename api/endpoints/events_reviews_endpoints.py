from datetime import datetime
from typing import List, Literal
from endpoints.users_endpoints import build_friend_object
from schemas.users import EventUser, UserReadShort
from cruds.tags_crud import TagsCRUD
from utilities.cities import city_name_to_coordinates, coordinates_to_city_name
from cruds.cities_crud import CitiesCRUD
from utilities.events import set_event_info
from schemas.files import ImageInfo
from cruds.events_cruds import EventsCRUD
from schemas.events import CreateEventReview, EventRead, EventReadFull, EventUpdate, InterestedStatus, ReadEventReview, ReadEventReviewShort
from utilities.files import save_image, validate_content_length
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from core.users_controller import current_user, current_organizer, optional_current_user
from db.session import get_async_session
from cruds.category_crud import CategoriesCRUD
api_router = APIRouter(
    prefix="/events/reviews", tags=["events_reviews"])


@api_router.get('/{review_id}', response_model=ReadEventReview)
async def get_event_review(
    review_id: uuid.UUID,
    session=Depends(get_async_session),
    current_user: User = Depends(optional_current_user)
):
    events_crud = EventsCRUD(session)
    event_review = await events_crud.get_event_review_by_id(review_id)
    if not event_review:
        raise HTTPException(status_code=404, detail="Отзыв не найден")
    event_review_object = ReadEventReview.model_validate(event_review)
    event_review_object.event = await set_event_info(
        db_event=event_review.event,
        session=session,
        current_user=current_user
    )
    return event_review_object


@api_router.put('/{review_id}', response_model=ReadEventReview)
async def update_event_review(
    review_id: uuid.UUID,
    review: CreateEventReview,
    session=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    events_crud = EventsCRUD(session)
    event_review = await events_crud.get_event_review_by_id(review_id)
    if not event_review:
        raise HTTPException(status_code=404, detail="Отзыв не найден")
    if event_review.user_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Нет доступа к этому отзыву")
    updated_review = await events_crud.update_event_review(event_review=event_review, text=review.text, rating=review.rating)
    return updated_review


@api_router.delete('/{review_id}', status_code=204)
async def delete_event_review(
    review_id: uuid.UUID,
    session=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    events_crud = EventsCRUD(session)
    event_review = await events_crud.get_event_review_by_id(review_id)
    if not event_review:
        raise HTTPException(status_code=404, detail="Отзыв не найден")
    if event_review.user_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Нет доступа к этому отзыву")
    await events_crud.delete(event_review)
