from fastapi import APIRouter
from . import student, advisor, dean, dba, auth

api = APIRouter()

# Mount all routes here
api.include_router(auth.router, prefix="/auth", tags=["auth"])
api.include_router(student.router, tags=["student"])
api.include_router(advisor.router, tags=["advisor"])
api.include_router(dean.router, tags=["dean"])
api.include_router(dba.router, tags=["dba"])
