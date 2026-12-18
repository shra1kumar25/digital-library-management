from fastapi import FastAPI

from app.db.session import Base, engine
from app.routers.auth import router as auth_router
from app.routers.books import router as books_router
from app.routers.loans import router as loans_router
from app.routers.users import router as users_router

app = FastAPI(
    title="Digital Library Management System",
    description="API for managing library books",
    version="1.0.0",
)

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(books_router)
app.include_router(loans_router)
