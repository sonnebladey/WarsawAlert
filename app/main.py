from fastapi import FastAPI 
from app.config import settings 
from app.api import reports, health 
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION, 
    debug=settings.DEBUG
)

app.add_middleware(
    CORSMiddleware, 
    allow_origins=settings.CORS_ORIGINS, #frontend origins
    allow_credentials=False, #credential cross origin request are permitted 
    allow_methods=["*"], #alloow http 
    allow_headers=["*"] #allow request headers "*" means all 
)

app.include_router(reports.router)
app.include_router(health.router)

# include_router - registers the endpoints from a router in the main
# FstAPI application
