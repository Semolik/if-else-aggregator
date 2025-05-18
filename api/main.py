from core.websocket_manager import WebsocketManager
from endpoints.files_endpoints import api_router as files_router
from endpoints.users_endpoints import api_router as users_router
from endpoints.auth_endpoints import api_router as auth_router
from endpoints.counterparties_endpoints import api_router as counterparties_router
from endpoints.counterparties_requests_endpoints import api_router as requests_router
from endpoints.categories_endpoints import api_router as categories_router
from endpoints.tags_endpoints import api_router as tags_router
from endpoints.events_endpoints import api_router as events_router
from endpoints.geo_endpoints import api_router as cities_router
from endpoints.search_endpoints import api_router as search_router
from endpoints.events_invitations_endpoints import api_router as events_invitations_router
from endpoints.events_reviews_endpoints import api_router as events_reviews_router
from endpoints.events_sessions_endpoints import api_router as events_sessions_router
from endpoints.experts_endpoints import api_router as experts_router
from endpoints.event_sessions_registrations_endpoints import api_router as event_sessions_registrations_router
from endpoints.notifications_endpoints import api_router as notifications_router
from endpoints.statistics_endpoints import api_router as statistics_router
from mock_data.generate import api_router as mock_data_router
from contextlib import asynccontextmanager
from fastapi import FastAPI
from db.init import init_db
from db.session import create_db_and_tables
import event_listener
from core.config import settings
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()

app.include_router(mock_data_router)
app.include_router(statistics_router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(files_router)
app.include_router(requests_router)
app.include_router(counterparties_router)
app.include_router(categories_router)
app.include_router(tags_router)
app.include_router(events_invitations_router)
app.include_router(events_router)
app.include_router(events_reviews_router)
app.include_router(experts_router)
app.include_router(events_sessions_router)
app.include_router(event_sessions_registrations_router)
app.include_router(notifications_router)
app.include_router(cities_router)
app.include_router(search_router)


main_app_lifespan = app.router.lifespan_context


@asynccontextmanager
async def lifespan_wrapper(app):
    await create_db_and_tables()
    await init_db()
    async with main_app_lifespan(app) as app_state:
        yield app_state


app.router.lifespan_context = lifespan_wrapper
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Content-Type", "Set-Cookie"]
)
