from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.staticfiles import StaticFiles

from .database import Base, engine
from .routes import users, portfolio, contact

app = FastAPI()   # ⚠️ THIS MUST EXIST
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# DB
Base.metadata.create_all(bind=engine)

# Static (for images)
app.mount("/app/uploads", StaticFiles(directory="app/uploads"), name="uploads")

# Routes
app.include_router(users.router, prefix="/users")
app.include_router(portfolio.router, prefix="/portfolio")
app.include_router(contact.router, prefix="/contact")