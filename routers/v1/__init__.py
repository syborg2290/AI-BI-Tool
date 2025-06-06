from fastapi import APIRouter
from routers.v1.sql_generator import router as sql_generator_router
from routers.v1.db_analyzer import router as db_analyzer_router

# Create a single API router that includes all sub-routers
api_router_v1 = APIRouter(prefix="/v1")

# Register individual routers
api_router_v1.include_router(sql_generator_router)
api_router_v1.include_router(db_analyzer_router)
