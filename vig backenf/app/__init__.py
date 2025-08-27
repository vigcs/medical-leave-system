from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from app.routes import api
from app import models  # ensure models are imported

# Create tables if not using Alembic migrations
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Medical Leave API")

# CORS configuration
origins = [
    "http://localhost:3000",   # React default
    "http://127.0.0.1:3000",
    "http://localhost:5173",   # Vite default
    "http://127.0.0.1:5173",
    "*"  # allow all origins (not recommended for production)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,      # or ["*"] for all
    allow_credentials=True,
    allow_methods=["*"],        # allow all methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],        # allow all headers
)

# Mount routers
app.include_router(api)

