from datetime import datetime
import uuid
from sqlalchemy import and_, func, select
from sqlalchemy.orm import selectinload
from models.user_models import User
from cruds.events_cruds import EventsCRUD
from models.files_models import File
from cruds.base_crud import BaseCRUD
from models.counterparty_models import CounterpartyRequest, CounterpartyType, \
    CounterpartyFilesRelation, LegalEntityAndOrganization, Passport, Counterparty, \
    CounterpartyFavoritesRelation, CounterpartyContacts, CounterpartyNotificationSubscription
from models.events_models import City, Event
from typing import Literal


class CounterpartiesCRUD(BaseCRUD):
    async def create_counterparty(
            self,
            user_id: uuid.UUID):
        """Создать нового контрагента"""
        counterparty = await self.create(Counterparty(
            user_id=user_id
        ))
        return counterparty

    async def get_counterparty_contacts(
            self,
            counterparty_id: uuid.UUID,
    ) -> CounterpartyContacts:
        """Получить контакты контрагента"""
        query = select(CounterpartyContacts).where(
            CounterpartyContacts.counterparty_id == counterparty_id)
        result = await self.db.execute(query)
        return result.scalars().first()

    async def create_counterparty_contacts(
            self,
            counterparty_id: uuid.UUID,
            phone: str = "",
            email: str = "",
            website: str = "",
            whatsapp: str = "",
            vk: str = "",
            telegram: str = "",
            ok: str = "",
    ) -> CounterpartyContacts:
        return await self.create(CounterpartyContacts(
            counterparty_id=counterparty_id,
            phone=phone,
            email=email,
            website=website,
            vk=vk,
            telegram=telegram,
            whatsapp=whatsapp,
            ok=ok

        ))

    async def update_counterparty_contacts(
            self,
            counterparty_contacts: CounterpartyContacts,
            phone: str,
            description: str,
            email: str,
            website: str,
            whatsapp: str,
            vk: str,
            telegram: str,
            ok: str,
    ) -> CounterpartyContacts:
        counterparty_contacts.phone = phone
        counterparty_contacts.email = email
        counterparty_contacts.website = website
        counterparty_contacts.whatsapp = whatsapp
        counterparty_contacts.vk = vk
        counterparty_contacts.telegram = telegram
        counterparty_contacts.ok = ok
        counterparty_contacts.description = description
        return await self.update(counterparty_contacts)

    @staticmethod
    def get_counterparty_load_relations():
        return [
            selectinload(Counterparty.user).options(
                selectinload(User.image),
            ),
            selectinload(Counterparty.contacts),
            selectinload(
                Counterparty.last_accepted_request).options(
                *CounterpartiesCRUD.get_counterparty_request_options()
            ),
            selectinload(Counterparty.last_request).options(
                *CounterpartiesCRUD.get_counterparty_request_options()
            ),]

    async def get_counterparty_by_id(self, id: uuid.UUID) -> Counterparty:
        """Получить контрагента по ID"""
        query = select(Counterparty).where(Counterparty.id == id).options(
            *CounterpartiesCRUD.get_counterparty_load_relations()
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def get_favorite_counterparties(
        self,
        user_id: uuid.UUID,
        query_string: str = None,
        page: int = 1,
        page_size: int = 10,
    ) -> list[Counterparty]:
        """Получить список любимых контрагентов"""
        end = page * page_size
        start = end - page_size
        query = select(Counterparty).join(
            CounterpartyFavoritesRelation,
            CounterpartyFavoritesRelation.counterparty_id == Counterparty.id,
        ).join(
            CounterpartyRequest,
            and_(
                CounterpartyRequest.counterparty_id == Counterparty.id,
                CounterpartyRequest.accepted == True,
            ),
        ).where(
            CounterpartyFavoritesRelation.user_id == user_id,
        ).distinct()

        if query_string:
            query = query.where(func.lower(CounterpartyRequest.name).like(
                f'%{query_string.lower()}%'))
        query = query.options(
            *CounterpartiesCRUD.get_counterparty_load_relations()
        ).slice(start, end)
        result = await self.db.execute(query)
        counterparty_list = result.scalars().all()
        return counterparty_list

    async def get_counterparty_favorites_relation(
            self,
            user_id: uuid.UUID,
            counterparty_id: uuid.UUID,
    ) -> CounterpartyFavoritesRelation:
        query = select(CounterpartyFavoritesRelation).where(
            CounterpartyFavoritesRelation.user_id == user_id,
            CounterpartyFavoritesRelation.counterparty_id == counterparty_id
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def create_counterparty_favorites_relation(
            self,
            user_id: uuid.UUID,
            counterparty_id: uuid.UUID,
    ) -> CounterpartyFavoritesRelation:
        return await self.create(CounterpartyFavoritesRelation(
            user_id=user_id,
            counterparty_id=counterparty_id
        ))

    async def update_counterparty_request(
            self,
            counterparty_request: CounterpartyRequest,
            edit_by_user_id: uuid.UUID,
            name: str,
            ogrn: str,
            inn: str,
            legal_address: str,
            actual_address: str,
    ) -> CounterpartyRequest:
        """Обновить данные контрагента"""
        counterparty_request.name = name
        counterparty_request.ogrn = ogrn
        counterparty_request.inn = inn
        counterparty_request.legal_address = legal_address
        counterparty_request.actual_address = actual_address
        counterparty_request.edit_by_user_id = edit_by_user_id
        await self.db.commit()
        return counterparty_request

    async def create_counterparty_request(
            self,
            counterparty_id: uuid.UUID,
            sphere_id: uuid.UUID,
            name: str,
            counterparty_type: CounterpartyType,
            files: list[File],
            ogrn: str,
            inn: str,
            legal_address: str,
            actual_address: str,
            passport_id: uuid.UUID | None = None,
            legal_entity_or_organization_id: uuid.UUID | None = None,
    ) -> CounterpartyRequest:
        counterparty_request = await self.create(CounterpartyRequest(
            sphere_id=sphere_id,
            counterparty_id=counterparty_id,
            name=name,
            legal_address=legal_address,
            actual_address=actual_address,
            counterparty_type=counterparty_type,
            ogrn=ogrn,
            legal_entity_or_organization_id=legal_entity_or_organization_id,
            passport_id=passport_id,
            inn=inn,
        ))
        if files:
            for file in files:
                await self.create(CounterpartyFilesRelation(
                    file_id=file.id,
                    counterparty_request_id=counterparty_request.id
                ))
        return counterparty_request

    @staticmethod
    def get_counterparty_request_options():
        return [
            selectinload(CounterpartyRequest.files), selectinload(
                CounterpartyRequest.passport),
            selectinload(CounterpartyRequest.legal_entity_or_organization),
            selectinload(CounterpartyRequest.sphere)
        ]

    async def get_counterparty_request_by_id(self, id: uuid.UUID) -> CounterpartyRequest:
        query = select(CounterpartyRequest).where(CounterpartyRequest.id == id).options(
            *self.get_counterparty_request_options()
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def update_counterparty_request_status(
            self, counterparty: CounterpartyRequest, status: bool | None = None
    ) -> CounterpartyRequest:
        if counterparty.accepted == status:
            return counterparty
        counterparty.accepted = status
        await self.db.commit()
        return counterparty

    async def get_passport_by_id(self, passport_id) -> Passport:
        query = select(Passport).where(
            Passport.id == passport_id)
        result = await self.db.execute(query)
        return result.scalars().first()

    async def update_passport(
            self,
            passport: Passport,
            first_name: str,
            last_name: str,
            patronymic: str,
            passport_series: str,
            passport_number: str,
            passport_date: str,
            passport_code: str,
            passport_address: str,
            passport_issued_by: str,
            birth_date: datetime,
    ) -> Passport:

        passport.first_name = first_name
        passport.last_name = last_name
        passport.patronymic = patronymic
        passport.passport_series = passport_series
        passport.passport_number = passport_number
        passport.passport_date = passport_date
        passport.passport_code = passport_code
        passport.passport_address = passport_address
        passport.passport_issued_by = passport_issued_by
        passport.birth_date = birth_date

        return await self.update(passport)

    async def create_passport(
            self,
            first_name: str,
            last_name: str,
            patronymic: str,
            passport_series: str,
            passport_number: str,
            passport_date: str,
            passport_code: str,
            passport_address: str,
            passport_issued_by: str,
            birth_date: datetime,
    ) -> Passport:
        passport = await self.create(Passport(
            first_name=first_name,
            last_name=last_name,
            patronymic=patronymic,
            passport_series=passport_series,
            passport_number=passport_number,
            passport_date=passport_date,
            passport_code=passport_code,
            passport_address=passport_address,
            passport_issued_by=passport_issued_by,
            birth_date=birth_date,
        ))
        return passport

    async def update_passport(
            self,
            passport: Passport,
            first_name: str,
            last_name: str,
            patronymic: str | None,
            birth_date: str,
            passport_series: str,
            passport_number: str,
            passport_date: str,
            passport_code: str,
            passport_address: str,
            passport_issued_by: str,


    ) -> Passport:
        passport.first_name = first_name
        passport.last_name = last_name
        passport.patronymic = patronymic
        passport.birth_date = birth_date
        passport.passport_series = passport_series
        passport.passport_number = passport_number
        passport.passport_date = passport_date
        passport.passport_code = passport_code
        passport.passport_address = passport_address
        passport.passport_issued_by = passport_issued_by
        await self.db.commit()
        return passport

    async def create_legal_entity_or_organization(
            self,
            kpp: str,
    ) -> LegalEntityAndOrganization:
        legal_entity_or_organization = await self.create(
            LegalEntityAndOrganization(
                kpp=kpp
            )
        )
        return legal_entity_or_organization

    async def get_legal_entity_or_organization_by_id(self, id):
        query = select(LegalEntityAndOrganization).where(
            LegalEntityAndOrganization.id == id)
        result = await self.db.execute(query)
        return result.scalars().first()

    async def update_legal_entity_or_organization(self, legal_entity_or_organization: LegalEntityAndOrganization, kpp: str):
        legal_entity_or_organization.kpp = kpp
        return await self.update(legal_entity_or_organization)

    async def get_counterparties_requests(self, status: Literal['accepted', 'rejected', 'pending', 'all'], user_id: uuid.UUID = None, query_string: str = None, page: int = 1,  page_size: int = 10):
        end = page * page_size
        start = end - page_size

        query = select(CounterpartyRequest).join(
            Counterparty,
            Counterparty.id == CounterpartyRequest.counterparty_id
        ).order_by(
            CounterpartyRequest.created_at.desc()
        ).options(
            *self.get_counterparty_request_options()
        )

        if user_id:
            query = query.where(Counterparty.user_id == user_id)
        if query_string:
            query = query.where(func.lower(CounterpartyRequest.name).like(
                f'%{query_string.lower()}%'))

        if status != 'all':
            if status == 'accepted':
                query = query.where(CounterpartyRequest.accepted == True)
            elif status == 'rejected':
                query = query.where(CounterpartyRequest.accepted == False)
            elif status == 'pending':
                query = query.where(CounterpartyRequest.accepted.is_(None))
            else:
                raise ValueError(f"Invalid status: {status}")

        query = query.slice(start, end)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_last_accepted_request(self, user_id: uuid.UUID) -> CounterpartyRequest | None:
        query = select(CounterpartyRequest).join(Counterparty, Counterparty.id == CounterpartyRequest.counterparty_id).where(
            Counterparty.user_id == user_id,
            CounterpartyRequest.accepted == True
        ).order_by(CounterpartyRequest.created_at.desc())
        result = await self.db.execute(query)
        return result.scalars().first()

    async def get_counterparties(self, user_id: uuid.UUID, accepted: bool = None):
        query = select(Counterparty).join(CounterpartyRequest, Counterparty.id == CounterpartyRequest.counterparty_id).where(Counterparty.user_id == user_id).options(
            *CounterpartiesCRUD.get_counterparty_load_relations(),
            selectinload(Counterparty.last_request).options(
                *self.get_counterparty_request_options()
            )
        )
        if accepted == True:
            query = query.where(CounterpartyRequest.accepted == True)
        query = query.distinct(Counterparty.id)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_counterparty_events(self, counterparty_id: uuid.UUID, status: Literal["all", "upcoming", "past", "now"], query_string: str, page: int = 1, page_size: int = 10):
        with self.db.no_autoflush:
            end = page * page_size
            start = end - page_size

            query = select(Event).join(
                Event.counterparty
            ).where(
                Event.counterparty_id == counterparty_id
            ).options(
                *EventsCRUD.get_load_event_relations()
            )

            if query_string:
                query = query.where(func.lower(Event.name).like(
                    f'%{query_string.lower()}%'))

            if status == "upcoming":
                query = query.where(Event.start_date > func.now())
            elif status == "past":
                query = query.where(Event.end_date < func.now())
            elif status == "now":
                query = query.where(func.date(Event.start_date)
                                    == func.current_date())

            query = query.order_by(Event.start_date.desc()).slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_most_popular_counterparty_events_city(self, counterparty_id: uuid.UUID) -> City:
        query = select(City).join(
            Event).where(
            Event.counterparty_id == counterparty_id
        ).group_by(City.id).order_by(func.count(Event.id).desc()).limit(1)
        result = await self.db.execute(query)
        return result.scalars().first()

    async def get_favorite_counterparties_events(
            self,
            user_id: uuid.UUID,
            status: Literal["all", "upcoming", "past", "now"],
            query_string: str = None,
            page: int = 1,
            page_size: int = 10,
    ) -> list[Event]:
        end = page * page_size
        start = end - page_size

        query = select(Event).join(CounterpartyRequest, Event.counterparty_id == CounterpartyRequest.counterparty_id).join(
            CounterpartyFavoritesRelation,
            CounterpartyFavoritesRelation.counterparty_id == Event.counterparty_id,
        ).join(
            Event.counterparty
        ).where(
            CounterpartyFavoritesRelation.user_id == user_id,
            CounterpartyRequest.accepted == True
        ).options(
            *EventsCRUD.get_load_event_relations()
        )

        if query_string:
            query = query.where(func.lower(Event.name).like(
                f'%{query_string.lower()}%'))

        if status == "upcoming":
            query = query.where(func.date(Event.start_date)
                                > func.current_date())
        elif status == "past":
            query = query.where(func.date(Event.end_date)
                                < func.current_date())
        elif status == "now":
            query = query.where(func.date(Event.start_date)
                                == func.current_date())

        query = query.order_by(Event.start_date.desc()).slice(start, end)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def create_counterparty_notification_subscription(
            self,
            user_id: uuid.UUID,
            counterparty_id: uuid.UUID,
    ) -> CounterpartyNotificationSubscription:
        return await self.create(CounterpartyNotificationSubscription(
            user_id=user_id,
            counterparty_id=counterparty_id
        ))

    async def get_counterparty_notification_subscription(
            self,
            user_id: uuid.UUID,
            counterparty_id: uuid.UUID,
    ) -> CounterpartyNotificationSubscription:
        query = select(CounterpartyNotificationSubscription).where(
            CounterpartyNotificationSubscription.user_id == user_id,
            CounterpartyNotificationSubscription.counterparty_id == counterparty_id
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def get_counterparty_notification_subscriptions(
            self,
            counterparty_id: uuid.UUID,
    ) -> list[CounterpartyNotificationSubscription]:
        query = select(CounterpartyNotificationSubscription).where(
            CounterpartyNotificationSubscription.counterparty_id == counterparty_id
        ).options(
            selectinload(CounterpartyNotificationSubscription.user)
        )
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_subscribed_counterparties(
            self,
            user_id: uuid.UUID,
            page: int = 1,
            query_string: str = None,
            page_size: int = 10,
    ) -> list[Counterparty]:
        end = page * page_size
        start = end - page_size

        query = select(Counterparty).join(
            CounterpartyRequest,
            CounterpartyRequest.counterparty_id == Counterparty.id,
        ).join(
            CounterpartyNotificationSubscription,
            CounterpartyNotificationSubscription.counterparty_id == Counterparty.id,
        ).where(
            CounterpartyNotificationSubscription.user_id == user_id,
            CounterpartyRequest.accepted == True
        ).distinct()
        query = query.options(
            *CounterpartiesCRUD.get_counterparty_load_relations()
        ).slice(start, end)
        if query_string:
            query = query.where(func.lower(Counterparty.last_accepted_request.name).like(
                f'%{query_string.lower()}%'))
        result = await self.db.execute(query)
        return result.scalars().all()
