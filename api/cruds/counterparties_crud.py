import uuid
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from models.files_models import File
from cruds.base_crud import BaseCRUD
from models.counterparty_models import CounterpartyRequest, CounterpartyType, CounterpartyFilesRelation, LegalEntityAndOrganization, Passport, Counterparty, CounterpartyFavoritesRelation
from schemas.counterparties import Counterparty as CounterpartySchema, CounterpartyCreateFieldsShortAccepted as CounterpartyCreateFieldsShortAcceptedSchema, CounterpartyInfo as CounterpartyInfoSchema, CounterpartyInfoPublic as CounterpartyInfoPublicSchema


class CounterpartiesCRUD(BaseCRUD):
    async def create_counterparty(
            self,
            user_id: uuid.UUID):
        """Создать нового контрагента"""
        counterparty = await self.create(Counterparty(
            user_id=user_id
        ))
        return counterparty

    async def get_counterparty_by_id(self, id: uuid.UUID) -> Counterparty:
        """Получить контрагента по ID"""
        query = select(Counterparty).where(Counterparty.id == id).options(
            selectinload(Counterparty.user), selectinload(
                Counterparty.last_accepted_request)
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def get_favorite_counterparties(
            self,
            user_id: uuid.UUID,
            page: int = 1,
            page_size: int = 10,
    ) -> list[CounterpartyInfoSchema]:
        """Получить список любимых контрагентов"""
        end = page * page_size
        start = end - page_size

        query = select(Counterparty).join(
            CounterpartyFavoritesRelation,
            CounterpartyFavoritesRelation.counterparty_id == Counterparty.id
        ).where(
            CounterpartyFavoritesRelation.user_id == user_id
        ).options(
            selectinload(Counterparty.user),
            selectinload(Counterparty.last_accepted_request).options(
                selectinload(CounterpartyRequest.files),
                selectinload(CounterpartyRequest.passport),
                selectinload(CounterpartyRequest.legal_entity_or_organization)
            )
        ).slice(start, end)

        result = await self.db.execute(query)
        counterparties = result.scalars().all()

        counterparty_list = []
        for counterparty in counterparties:
            if counterparty.last_accepted_request and counterparty.last_accepted_request.accepted:
                counterparty_list.append(CounterpartyInfoSchema(
                    id=counterparty.id,
                    data=CounterpartyInfoPublicSchema.model_validate(
                        counterparty.last_accepted_request),
                ))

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

    async def create_counterparty_request(
            self,
            counterparty_id: uuid.UUID,
            name: str,
            phone: str,
            email: str,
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
            counterparty_id=counterparty_id,
            name=name,
            legal_address=legal_address,
            phone=phone,
            email=email,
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

    async def get_counterparty_request_by_id(self, id: uuid.UUID) -> CounterpartyRequest:
        query = select(CounterpartyRequest).where(CounterpartyRequest.id == id).options(
            selectinload(CounterpartyRequest.files), selectinload(
                CounterpartyRequest.passport),
            selectinload(CounterpartyRequest.legal_entity_or_organization),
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

    async def create_passport(
            self,
            first_name: str,
            last_name: str,
            middle_name: str,
            series: str,
            number: str,
            issued_by: str,
            issued_date: str,
            issued_code: str,
    ) -> Passport:
        passport = await self.create(Passport(
            first_name=first_name,
            last_name=last_name,
            middle_name=middle_name,
            series=series,
            number=number,
            issued_by=issued_by,
            issued_date=issued_date,
            issued_code=issued_code
        ))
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

    async def get_counterparties_requests(self, user_id: uuid.UUID = None, page: int = 1, page_size: int = 10):
        end = page * page_size
        start = end - page_size

        query = select(CounterpartyRequest).join(Counterparty, Counterparty.id == CounterpartyRequest.counterparty_id).order_by(CounterpartyRequest.created_at.desc()).options(
            selectinload(CounterpartyRequest.files),
            selectinload(CounterpartyRequest.passport),
            selectinload(CounterpartyRequest.legal_entity_or_organization),
        )

        if user_id:
            query = query.where(Counterparty.user_id == user_id)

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

    async def get_counterparty(self, counterparty: Counterparty) -> CounterpartySchema:
        last_request_query = select(CounterpartyRequest).where(
            CounterpartyRequest.counterparty_id == counterparty.id).order_by(CounterpartyRequest.created_at.desc())
        last_request_result = await self.db.execute(last_request_query)
        last_request = last_request_result.scalars().first()

        last_accepted_request = await self.get_last_accepted_request(counterparty.id)
        return CounterpartySchema(
            id=counterparty.id,
            user_id=counterparty.user_id,
            data=CounterpartyCreateFieldsShortAcceptedSchema.model_validate(
                last_accepted_request) if last_accepted_request else CounterpartyCreateFieldsShortAcceptedSchema.model_validate(
                last_request),
            last_request=CounterpartyCreateFieldsShortAcceptedSchema.model_validate(
                last_request),
        )

    async def get_counterparties(self, user_id: uuid.UUID) -> list[CounterpartySchema]:
        query = select(Counterparty).where(Counterparty.user_id == user_id)
        counterparties = []
        result = await self.db.execute(query)
        for counterparty in result.scalars().all():
            counterparty_data = await self.get_counterparty(counterparty)
            counterparties.append(counterparty_data)
        return counterparties
