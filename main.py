import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from config import settings
from database import Base, engine, SessionLocal
from models import User, UserRole
from auth import hash_password
from routers import auth as auth_router
from routers import cakes as cakes_router
from routers import orders as orders_router
import models

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cakebyafiah")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # সার্ভার স্টার্ট হওয়ার সময় টেবিল ক্রিয়েট এবং অ্যাডমিন সিডিং হবে
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == settings.ADMIN_EMAIL.lower()).first()
        if not admin:
            admin = User(
                name=settings.ADMIN_NAME,
                email=settings.ADMIN_EMAIL.lower(),
                hashed_password=hash_password(settings.ADMIN_PASSWORD),
                role=UserRole.admin,
            )
            db.add(admin)
            db.commit()
            logger.info("Seeded initial admin account: %s", settings.ADMIN_EMAIL)
    finally:
        db.close()
    yield
import models
from database import engine

app = FastAPI(
    title="CakebyAfiah API",
    description="Backend API powering the CakebyAfiah cake ordering platform.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Invalid request data", "errors": exc.errors()},
    )

@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Something went wrong on our end. Please try again shortly."},
    )

@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "service": "CakebyAfiah API"}

@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}

app.include_router(auth_router.router)
app.include_router(cakes_router.router)
app.include_router(orders_router.router)