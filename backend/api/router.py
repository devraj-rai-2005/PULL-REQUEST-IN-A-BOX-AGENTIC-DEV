from fastapi import APIRouter
from backend.api.endpoints.runs import router as runs_router
from backend.api.endpoints.ws import ws_router

api_router = APIRouter()
api_router.include_router(runs_router)
api_router.include_router(ws_router)