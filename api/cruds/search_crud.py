import uuid

from sqlalchemy import Text, cast, desc, func, literal_column, select, union_all
from sqlalchemy.orm import selectinload

from cruds.base_crud import BaseCRUD
from models.tags_models import Tag, FavoriteTagRelation
from models.counterparty_models import Counterparty, CounterpartyFavoritesRelation, CounterpartyRequest
from models.events_models import Event, EventUserInterested, EventTagRelation
from schemas.search import SearchEntity
from cruds.events_cruds import EventsCRUD
from cruds.tags_crud import TagsCRUD
from cruds.counterparties_crud import CounterpartiesCRUD


class SearchCRUD(BaseCRUD):

    async def search(
        self,
        query: str,
        page: int = 1,
        page_size: int = 10,
    ) -> list[SearchEntity]:

        # поиск по всем моделям (Tag, Counterparty, Event) отсортированным по популярности в одном запросе

        label_entity_type = "entity_type"
        label_id = "id"
        event_entity_type = "event"
        tag_entity_type = "tag"
        counterparty_entity_type = "counterparty"
        usage_count = "usage_count"
        q1 = select(
            cast(Tag.id, Text).label(label_id),
            func.count(EventTagRelation.tag_id).label(usage_count),
            literal_column(f"'{tag_entity_type}'").label(label_entity_type)
        ).outerjoin(
            FavoriteTagRelation, Tag.id == FavoriteTagRelation.tag_id
        ).outerjoin(
            EventTagRelation, Tag.id == EventTagRelation.tag_id
        ).filter(
            func.lower(Tag.name).contains(query.lower())
        ).group_by(Tag.id).order_by(func.count(EventTagRelation.tag_id).desc())

        q2 = select(
            cast(Counterparty.id, Text).label(label_id),
            func.count(CounterpartyFavoritesRelation.counterparty_id).label(
                usage_count),
            literal_column(f"'{counterparty_entity_type}'").label(
                label_entity_type)
        ).join(
            CounterpartyRequest,
            (Counterparty.id == CounterpartyRequest.counterparty_id) &
            (CounterpartyRequest.accepted == True)
        ).outerjoin(
            CounterpartyFavoritesRelation,
            Counterparty.id == CounterpartyFavoritesRelation.counterparty_id
        ).filter(
            func.lower(CounterpartyRequest.name).contains(query.lower())
        ).group_by(Counterparty.id)

        q3 = select(
            cast(Event.id, Text).label(label_id),
            func.count(EventUserInterested.event_id).label(
                usage_count),
            literal_column(f"'{event_entity_type}'").label(label_entity_type)
        ).outerjoin(
            EventUserInterested, Event.id == EventUserInterested.event_id
        ).filter(
            func.lower(Event.name).contains(query.lower())
        ).group_by(Event.id)
        query = union_all(q1, q2, q3)
        query = query.order_by(desc(usage_count))
        end = page * page_size
        start = end - page_size
        query = query.slice(start, end)
        result = await self.db.execute(query)
        result = result.all()
        search_entities = []
        for entity in result:
            entity_id = uuid.UUID(entity[0])
            entity_type = entity[2]
            entity_data_json = None
            if entity_type == event_entity_type:
                entity_data = await EventsCRUD(self.db).get_event_by_id(
                    event_id=entity_id,
                    load_relations=True
                )
            elif entity_type == tag_entity_type:
                entity_data = await TagsCRUD(self.db).get_tag_by_id(
                    tag_id=entity_id,
                )
            elif entity_type == counterparty_entity_type:
                entity_data = await CounterpartiesCRUD(self.db).get_counterparty_by_id(
                    counterparty_id=entity_id,
                )
            search_entities.append(SearchEntity(
                id=entity_id,
                entity_type=entity_type,
                entity_data=entity_data
            ))
        return search_entities
