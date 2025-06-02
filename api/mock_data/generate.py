from db.session import get_async_session, AsyncSession, get_async_session_context
from langchain_gigachat.chat_models import GigaChat
from langchain_core.messages import HumanMessage, SystemMessage
from PIL import Image as PillowImage
from string import ascii_letters
import random
import requests
import json
from cruds.views_crud import ViewsCRUD
from utilities.cities import city_name_to_coordinates, geocoder_yandex_request
from models.events_models import EventRegistration, EventRegistrationStatus, EventReview, EventSession, EventUserInterested

from endpoints.geo_endpoints import coordinates_to_address, geocoder_request
from cruds.counterparties_crud import CounterpartiesCRUD
from cruds.category_crud import CategoriesCRUD

from models.user_models import User, UserRole
from cruds.events_cruds import EventsCRUD
from db.session import get_async_session
from models.counterparty_models import CounterpartyFavoritesRelation, CounterpartyType
from utilities.files import get_file_path, get_image_path
from models.files_models import File, Image
from cruds.base_crud import BaseCRUD
from cruds.tags_crud import TagsCRUD
from cruds.cities_crud import CitiesCRUD
from fastapi import APIRouter, Depends, HTTPException
import os
from core.users_controller import current_admin
from bs4 import BeautifulSoup
from datetime import datetime, time, timedelta
import io
import shutil
from typing import List, Literal, Optional
import uuid
from faker import Faker
from sqlalchemy import insert, select, func
fake = Faker('ru_RU')
api_router = APIRouter(prefix="/mock-data", tags=["mock-data"])


async def create_user(email: str, password: str, name: str, creation_date: datetime = datetime.now(), role: UserRole = UserRole.USER, is_verified: bool = True):
    print(
        f"create user {email}{name}")
    async with get_async_session_context() as session:
        user = await CitiesCRUD(session).create(
            User(
                email=email,
                created_at=creation_date,
                hashed_password=password,
                name=name,
                role=role,
                is_verified=is_verified
            ))
        return user


def generate_event_name_and_description(giga, system_message, human_message):
    messages = [
        SystemMessage(
            content=system_message
        ),
        HumanMessage(content=human_message)
    ]
    res = giga.invoke(messages)
    return res.content


cities = [
    {
        'name': 'Москва',
        'latitude': 55.7558,
        'longitude': 37.6173
    },
    {
        'name': 'Санкт-Петербург',
        'latitude': 59.9387,
        'longitude': 30.3162
    },
    {
        'name': 'Рязань',
        'latitude': 54.6092,
        'longitude': 39.7373
    },

    {
        'name': 'Калуга',
        'latitude': 54.5146,
        'longitude': 36.2626
    },
]


@api_router.post('/{event_id}/reviews/generate')
async def generate_event_reviews(
    event_id: uuid.UUID,
    count: int,
    db=Depends(get_async_session),
    current_user: User = Depends(current_admin),
):
    if not os.getenv('GIGACHAT_API_KEY'):
        raise HTTPException(
            status_code=500, detail="GigaChat API key is not set in environment variables")
    giga = GigaChat(
        credentials=os.getenv('GIGACHAT_API_KEY'),
        verify_ssl_certs=False,
    )

    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    for _ in range(count):
        name = fake.name()
        email = fake.email()
        password = ''.join([random.choice(ascii_letters)
                            for _ in range(10)])
        user = await create_user(
            email=email,
            password=password,
            name=name,
            role=UserRole.USER,
            is_verified=True,
        )
        await events_crud.create_event_review(
            event_id=event_id,
            user_id=user.id,
            text=fake.text(),
            rating=random.randint(1, 5)
        )


@api_router.post('/generate/blocks')
async def generate_blocks(
    db=Depends(get_async_session),
    current_user: User = Depends(current_admin),
):
    ...


@api_router.post("/generate/new")
async def generate_mock_data_new(
    db=Depends(get_async_session),
    current_user: User = Depends(current_admin),
):
    if not os.getenv('GIGACHAT_API_KEY'):
        raise HTTPException(
            status_code=500, detail="GigaChat API key is not set in environment variables")
    giga = GigaChat(
        credentials=os.getenv('GIGACHAT_API_KEY'),
        verify_ssl_certs=False,
    )
    spheres = json.loads(open("mock_data/data-son-new.json").read())
    events_count = 0
    for sphere in spheres:
        for category in sphere['categories']:
            for counterparty in category['counterparties']:
                events_count += len(counterparty['events'])
    current_event_index = 0

    for index, sphere in enumerate(spheres):
        print(f"prepare sphere {sphere['name']}")
        sphere_description = generate_event_name_and_description(
            giga,
            system_message="Придумай описание сферы деятельности (это подраздел на сайте агрегатора мероприятий который будет содержать соответвенные категории) (Отвечай без рассуждений чистым ответом)",
            human_message=f"Название сферы: {spheres[index]['name']}"
        )

        db_sphere = await CategoriesCRUD(db).create_category(
            name=sphere['name'],
            description=sphere_description,
        )
        for index_category, category in enumerate(sphere['categories']):
            print(
                f"prepare category {category['name']} of sphere {sphere['name']}")
            category_description = generate_event_name_and_description(
                giga,
                system_message="Придумай описание категории (это подраздел на сайте агрегатора мероприятий который будет содержать соответвующие мероприятия) (Отвечай без рассуждений чистым ответом)",
                human_message=f"Название категории: {spheres[index]['categories'][index_category]['name']}"
            )
            db_category = await CategoriesCRUD(db).create_category(
                name=category['name'],
                description=category_description,
                parent_id=db_sphere.id
            )
            for index_couterparty, counterparty in enumerate(category['counterparties']):
                print(
                    f"prepare counterparty {counterparty['name']} of category {category['name']} of sphere {sphere['name']}")

                name = fake.name()
                email = fake.email()
                password = ''.join([random.choice(ascii_letters)
                                    for _ in range(10)])
                user = await create_user(
                    email=email,
                    password=password,
                    name=name,
                    role=UserRole.ORGANIZER,
                    is_verified=True,
                    creation_date=datetime.now() - timedelta(days=30) -
                    timedelta(days=random.randint(1, 30))
                )
                db_counterparty = await CounterpartiesCRUD(db).create_counterparty(
                    user_id=user.id,
                )
                db_counterparty = await CounterpartiesCRUD(db).get_counterparty_by_id(id=db_counterparty.id)
                counterparty_id = db_counterparty.id
                await CounterpartiesCRUD(db).create_counterparty_contacts(
                    counterparty_id=counterparty_id,
                    email=email,
                    vk=random.choice(['', 'https://vk.com/qislorddev']),
                    telegram=random.choice(['',  "https://t.me/qislordDev"]),
                    phone=''.join([str(random.randint(0, 9))
                                  for _ in range(10)]),
                    website=random.choice(
                        ['', '', 'https://vk.com/qislorddev',  "https://t.me/qislordDev"]),
                    ok='',
                    whatsapp='+7'+''.join([str(random.randint(0, 9))
                                           for _ in range(10)]),
                )
                document_path = 'mock_data/document.txt'
                content = open(document_path, 'rb').read()

                original_file_name = 'document.txt'
                buf = io.BytesIO(content)
                buf.name = original_file_name

                file_model = await BaseCRUD(db).create(File(file_name=original_file_name))
                file_path = get_file_path(file=file_model)
                with open(file_path, 'wb') as f:
                    f.write(buf.read())
                counterparty_type = counterparty['counterparty_type']
                legal_entity_or_organization_id = None
                passport_id = None
                address = fake.address()
                if counterparty_type == 'LegalEntityAndOrganization':
                    legal_entity_or_organization_id = (await CounterpartiesCRUD(db).create_legal_entity_or_organization(
                        kpp=str(random.randint(100000000, 999999999))
                    )).id
                else:
                    first_name = fake.name()
                    last_name = fake.last_name()
                    patronymic = fake.middle_name()

                    passport_id = (await CounterpartiesCRUD(db).create_passport(
                        first_name=first_name,
                        last_name=last_name,
                        patronymic=patronymic,
                        birth_date=datetime.now(),
                        passport_series=str(random.randint(1000, 9999)),
                        passport_number=str(random.randint(100000, 999999)),
                        passport_date=datetime.now(),
                        passport_code=str(random.randint(100000, 999999)),
                        passport_address=address,
                        passport_issued_by="Отдел УФМС России по городу Москве",
                    )).id

                counterparty_request = await CounterpartiesCRUD(db).create_counterparty_request(
                    counterparty_id=counterparty_id,
                    sphere_id=db_sphere.id,
                    name=counterparty['name'],
                    counterparty_type=CounterpartyType.LegalEntityAndOrganization if counterparty[
                        'counterparty_type'] == 'LegalEntityAndOrganization' else CounterpartyType.IndividualEntrepreneur,
                    files=[file_model],
                    ogrn=str(random.randint(1000000000000, 9999999999999)),
                    inn=str(random.randint(1000000000, 9999999999)),
                    legal_address=address,
                    actual_address=address,
                    legal_entity_or_organization_id=legal_entity_or_organization_id,
                    passport_id=passport_id,
                )

                await CounterpartiesCRUD(db).update_counterparty_request_status(
                    counterparty_request,
                    status=True,
                )

                for index_event, event in enumerate(counterparty['events']):
                    print(
                        f"prepare event {current_event_index} of {events_count} - {event['name']}")
                    current_event_index += 1
                    if random.randint(0, 2) == 0:
                        startDate = datetime.now() - timedelta(
                            days=random.randint(0, 10))
                    else:
                        startDate = datetime.now() + timedelta(
                            days=random.randint(0, 10)+5)

                    image_path_preview = event['image-preview']
                    image_path_detail = event['detail-image']

                    # convert by pillow to png
                    try:
                        image_preview = PillowImage.open(os.path.join(
                            os.path.dirname(__file__), image_path_preview))
                        image_preview.thumbnail((1000, 1000))
                        image_detail = PillowImage.open(os.path.join(
                            os.path.dirname(__file__), image_path_detail))
                        image_detail.thumbnail((2000, 2000))
                    except Exception as e:
                        print(f"Error handling image: {e}")
                        continue
                    preview = await BaseCRUD(db).create(Image())
                    detail = await BaseCRUD(db).create(Image())
                    image_path = get_image_path(image=preview)
                    detail_image_path = get_image_path(image=detail)
                    image_preview.save(image_path)
                    image_detail.save(detail_image_path)
                    tags = event['tags']
                    db_tags = []
                    for tag_name in tags:
                        tag = await TagsCRUD(db).get_tag_by_name(tag_name)
                        if not tag:
                            tag = await TagsCRUD(db).create_tag(tag_name)
                        db_tags.append(tag)
                    city = await CitiesCRUD(db).get_city_by_name(
                        event['city']
                    )
                    if not city:
                        info = city_name_to_coordinates(
                            city_name=event['city'])

                        latitude = info[0].latitude if info else random.uniform(
                            50, 60)
                        longitude = info[0].longitude if info else random.uniform(
                            50, 60)
                        city = await CitiesCRUD(db).create_city(
                            name=event['city'],
                            latitude=latitude,
                            longitude=longitude,
                        )

                    coordinates = event['coordinates']
                    if coordinates:
                        latitude, longitude = coordinates.split(',')
                        is_online = False
                    else:
                        is_online = True
                        latitude = None
                        longitude = None
                    time_range = random.randint(1, 4)
                    has_popular_expert = True in [
                        expert['isPopular'] for expert in event['experts']]
                    db_event = await EventsCRUD(db).create_event(
                        name=event['name'],
                        description=event['description'],
                        start_date=startDate,
                        end_date=startDate +
                        (timedelta(days=time_range) if event['periodic'] else timedelta(
                            hours=time_range)),
                        link=event.get('link-resourse') or '',
                        online=is_online,
                        location=event['city'] if is_online else event['location'],
                        latitude=latitude,
                        longitude=longitude,
                        category_id=db_category.id,
                        counterparty_id=counterparty_id,
                        preview_image_id=preview.id,
                        detail_image_id=detail.id,
                        tags_ids=list(set([tag.id for tag in db_tags])),
                        city_id=city.id,
                        use_marking=has_popular_expert,
                        periodic=event['periodic'],
                    )
                    if event['periodic']:
                        session_duration = random.randint(1, 4)
                        startTime = time(
                            hour=random.randint(9, 15),
                            minute=0,
                        )
                        for i in range(time_range):
                            start_date = startDate + \
                                timedelta(days=i, hours=startTime.hour)
                            end_date = startDate + timedelta(
                                days=i, hours=startTime.hour+session_duration)

                            await EventsCRUD(db).create_event_session(
                                event_id=db_event.id,
                                start_date=start_date,
                                end_date=end_date,
                            )
                    else:
                        startTime = time(
                            hour=random.randint(9, 15),
                            minute=0,
                        )
                        start_date = startDate + \
                            timedelta(hours=startTime.hour)
                        end_date = startDate + \
                            timedelta(hours=startTime.hour+time_range)

                        await EventsCRUD(db).create_event_session(
                            event_id=db_event.id,
                            start_date=start_date,
                            end_date=end_date,
                        )

                    for experts in event['experts']:
                        expert_image_path = os.path.join(
                            os.path.dirname(__file__), experts['image'])
                        expert_image_id = None
                        if os.path.exists(expert_image_path):
                            expert_image = PillowImage.open(os.path.join(
                                os.path.dirname(__file__), expert_image_path))
                            expert_image.thumbnail((2000, 2000))
                            expert = await BaseCRUD(db).create(Image())
                            expert_image_path = get_image_path(image=expert)
                            expert_image.save(expert_image_path)
                            expert_image_id = expert.id
                        expert_position = generate_event_name_and_description(
                            giga,
                            system_message="Придумай должность эксперта (Отвечай только на вопрос должностью, отвечай без кавычек) на мепроприятие (я дам название и описание)",
                            human_message=f"Название: {db_event.name}\nОписание:{db_event.description}"
                        )
                        expert = await EventsCRUD(db).create_event_expert(
                            event_id=db_event.id,
                            name=experts['name'],
                            position=expert_position,
                            order=0,
                            image_id=expert_image_id,

                        )
                    rating_type = random.choice(['good', 'normal', 'bad'])
                    for _ in range(random.randint(5, 20)):

                        user_name = fake.name()
                        user_email = fake.email()
                        user_password = ''.join([random.choice(ascii_letters)
                                                 for _ in range(10)])
                        user_create_date = datetime.now() - timedelta(days=random.randint(10, 40))
                        user_view = await create_user(
                            email=user_email,
                            password=user_password,
                            name=user_name,
                            role=UserRole.USER,
                            is_verified=True,
                            creation_date=user_create_date
                        )

                        await ViewsCRUD(db).create_view(
                            user_id=user_view.id,
                            entity_id=db_event.id,
                            entity_type='event',
                            user_agent=fake.user_agent(),
                            ip_address=fake.ipv4(),
                            created_at=user_create_date +
                            timedelta(
                                days=random.randint(0, time_range) if event['periodic'] else 0)
                        )
                        if random.randint(0, 2) == 0:
                            await ViewsCRUD(db).create_view(
                                user_id=user_view.id,
                                entity_id=counterparty_id,
                                entity_type='counterparty',
                                user_agent=fake.user_agent(),
                                ip_address=fake.ipv4(),
                                created_at=user_create_date +
                                timedelta(
                                    days=random.randint(0, time_range) if event['periodic'] else 0)
                            )
                    for _ in range(random.randint(5, 20)):
                        if random.choice([True, False]):
                            user_name = fake.name()
                            user_email = fake.email()
                            user_password = ''.join([random.choice(ascii_letters)
                                                     for _ in range(10)])
                            user = await create_user(
                                email=user_email,
                                password=user_password,
                                name=user_name,
                                role=UserRole.USER,
                                is_verified=True,
                                creation_date=datetime.now() - timedelta(days=random.randint(10, 40))
                            )
                        else:
                            user = await db.execute(
                                select(User).order_by(func.random()).limit(1))
                            user = user.scalars().first()
                        if random.randint(0, 2) == 0:
                            await ViewsCRUD(db).create_view(
                                user_id=user.id,
                                entity_id=db_event.id,
                                entity_type='event',
                                user_agent=fake.user_agent(),
                                ip_address=fake.ipv4(),
                                created_at=datetime.now() -
                                timedelta(days=random.randint(0, 30))
                            )
                        if random.randint(0, 2) == 0:
                            has_relation = await db.execute(
                                select(CounterpartyFavoritesRelation).where(
                                    CounterpartyFavoritesRelation.user_id == user.id,
                                    CounterpartyFavoritesRelation.counterparty_id == counterparty_id
                                )
                            )
                            has_relation = has_relation.scalars().first()
                            if not has_relation:
                                await ViewsCRUD(db).create(
                                    CounterpartyFavoritesRelation(
                                        user_id=user.id,
                                        counterparty_id=counterparty_id,
                                        created_at=datetime.now() -
                                        timedelta(days=random.randint(0, 30))
                                    )
                                )
                        if db_event and user:
                            user_id = user.id
                            interested_relation = await EventsCRUD(db).get_interested_event_relation(
                                event_id=db_event.id, user_id=user_id
                            )
                            if not interested_relation and user:
                                if random.random() < 0.7:
                                    days_offset = random.randint(0, 1)
                                else:
                                    days_offset = random.randint(0, time_range)
                                view = await EventsCRUD(db).create(EventUserInterested(
                                    event_id=db_event.id,
                                    user_id=user_id,
                                    created_at=user.created_at +
                                    (timedelta(days=days_offset) if event['periodic'] else timedelta(
                                        hours=random.randint(0, time_range) + 1))
                                ))
                                await ViewsCRUD(db).create_view(
                                    user_id=user_id,
                                    entity_id=db_event.id,
                                    entity_type='event',
                                    user_agent=fake.user_agent(),
                                    ip_address=fake.ipv4(),
                                    created_at=view.created_at
                                )
                                await ViewsCRUD(db).create_view(
                                    user_id=user_id,
                                    entity_id=db_event.id,
                                    entity_type='event',
                                    user_agent=fake.user_agent(),
                                    ip_address=fake.ipv4(),
                                    created_at=view.created_at)

                            # select random session and register user
                            sessions = await db.execute(
                                select(EventSession).where(
                                    EventSession.event_id == db_event.id
                                ).order_by(func.random())
                            )
                            sessions = sessions.scalars().all()
                            for session in sessions:

                                registration = await EventsCRUD(db).create(
                                    EventRegistration(
                                        session_id=session.id,
                                        user_id=user_id,
                                        created_at=start_date -
                                        timedelta(
                                            days=random.randint(0, 30)),
                                    )
                                )
                                registration.status = random.choice(
                                    [EventRegistrationStatus.ACCEPTED, EventRegistrationStatus.REJECTED])
                                max_delta = (
                                    start_date - registration.created_at)
                                if max_delta.days > 0:
                                    registration.updated_at = registration.created_at + timedelta(
                                        days=random.randint(
                                            0, max_delta.days - 1)
                                    )
                                else:
                                    hours_range = int(
                                        max_delta.total_seconds() // 3600)
                                    if hours_range > 0:
                                        registration.updated_at = registration.created_at + timedelta(
                                            hours=random.randint(
                                                0, hours_range - 1)
                                        )
                                registration = await EventsCRUD(db).update(
                                    registration)

                                if random.randint(0, 4) == 0:
                                    continue
                                if rating_type == 'good':
                                    rating = random.randint(4, 5)
                                if rating_type == 'normal':
                                    rating = random.randint(3, 5)
                                if rating_type == 'bad':
                                    rating = random.randint(1, 3)
                                prompt_for_review = f"Напиши отзыв о мероприятии на {rating} из 5 (не более 500 символов), не прописывай слово отзыв в ответе, давай чистый ответ"
                                review = generate_event_name_and_description(
                                    giga,
                                    prompt_for_review, f'Название мероприятия: {db_event.name}, описание мероприятия: {db_event.description}').replace('"', '')
                                if random.randint(0, 2) != 0:
                                    created_at = start_date + (timedelta(
                                        days=random.randint(0, time_range)) if event['periodic'] else timedelta(
                                        hours=random.randint(0, time_range) + 1))
                                else:
                                    created_at = start_date - (timedelta(
                                        days=random.randint(0, 10)) if event['periodic'] else timedelta(
                                        hours=random.randint(0, time_range) + 1))
                                await EventsCRUD(db).create(EventReview(
                                    user_id=user_id,
                                    event_id=db_event.id,
                                    text=review if len(
                                        review) < 500 else review[:500],
                                    rating=rating,
                                    created_at=created_at
                                ))
                                for offset in range(random.randint(0, 15)):

                                    await ViewsCRUD(db).create_view(
                                        user_id=user_id,
                                        entity_id=db_event.id,
                                        entity_type='event',
                                        user_agent=fake.user_agent(),
                                        ip_address=fake.ipv4(),
                                        created_at=start_date +
                                        timedelta(
                                            days=offset)
                                    )
                                    await ViewsCRUD(db).create_view(
                                        user_id=user_id,
                                        entity_id=counterparty_id,
                                        entity_type='counterparty',
                                        user_agent=fake.user_agent(),
                                        ip_address=fake.ipv4(),
                                        created_at=start_date +
                                        timedelta(
                                            days=offset)
                                    )
