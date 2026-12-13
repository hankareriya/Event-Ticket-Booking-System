
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.dependencies import engine, Base

# Register all database models.
from app.models.user import User
from app.models.event import Event
from app.models.booking import Booking
from app.models.waitlist import Waitlist
from app.models.ticket import Ticket

from app.api.routes.auth import router as auth_router
from app.api.routes.events import router as events_router
from app.api.routes.bookings import router as bookings_router
from app.api.routes.booking_history import router as booking_history_router
from app.api.routes.waitlist import router as waitlist_router
from app.api.routes.tickets import router as tickets_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Event Ticket Booking System",
    description="Event booking, waitlist and digital ticket management API",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)
app.include_router(booking_history_router)
app.include_router(waitlist_router)
app.include_router(tickets_router)


@app.get("/")
def root():
    return {
        "message": "Event Ticket Booking System API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
