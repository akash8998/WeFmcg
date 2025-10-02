from fastapi import FastAPI, APIRouter, Depends
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import os
import logging
from pathlib import Path
from contextlib import asynccontextmanager

# Import all controllers
from controllers.auth_controller import router as auth_router
from controllers.user_controller import router as user_router
from controllers.shop_controller import router as shop_router
from controllers.vehicle_controller import router as vehicle_router
from controllers.feedback_controller import router as feedback_router
from controllers.contact_request_controller import router as contact_request_router
from controllers.notification_controller import router as notification_router
from controllers.dashboard_controller import router as dashboard_router

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
db_name = os.environ['DB_NAME']
client = None
database = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global client, database
    client = AsyncIOMotorClient(mongo_url)
    database = client[db_name]
    
    # Test connection
    try:
        await client.admin.command('ping')
        logging.info("Successfully connected to MongoDB")
    except Exception as e:
        logging.error(f"Failed to connect to MongoDB: {e}")
        raise
    
    yield
    
    # Shutdown
    if client:
        client.close()
        logging.info("MongoDB connection closed")

# Create the main app
app = FastAPI(
    title="Supply Chain Management System",
    description="Comprehensive supply chain management with multi-role support",
    version="1.0.0",
    lifespan=lifespan
)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Dependency to get database instance
async def get_database() -> AsyncIOMotorDatabase:
    return database

# Basic health check
@api_router.get("/")
async def root():
    return {
        "message": "Supply Chain Management System API", 
        "status": "healthy",
        "version": "1.0.0"
    }

@api_router.get("/health")
async def health_check():
    try:
        # Test database connection
        await database.command("ping")
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }

# Helper to inject database dependency into router functions
def add_db_to_router(router):
    for route in router.routes:
        if hasattr(route, 'endpoint'):
            original_endpoint = route.endpoint
            
            # Create a new endpoint that injects the database
            async def new_endpoint(*args, **kwargs):
                kwargs['db'] = database
                return await original_endpoint(*args, **kwargs)
            
            # Preserve function metadata
            new_endpoint.__name__ = original_endpoint.__name__
            new_endpoint.__annotations__ = getattr(original_endpoint, '__annotations__', {})
            
            route.endpoint = new_endpoint

# Add database injection to all routers
add_db_to_router(auth_router)
add_db_to_router(user_router)
add_db_to_router(shop_router)
add_db_to_router(vehicle_router)
add_db_to_router(feedback_router)
add_db_to_router(contact_request_router)
add_db_to_router(notification_router)
add_db_to_router(dashboard_router)

# Include all routers in the API router
api_router.include_router(auth_router)
api_router.include_router(user_router)
api_router.include_router(shop_router)
api_router.include_router(vehicle_router)
api_router.include_router(feedback_router)
api_router.include_router(contact_request_router)
api_router.include_router(notification_router)
api_router.include_router(dashboard_router)

# Include the API router in the main app
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global exception handler
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "message": "Validation error",
            "details": exc.errors()
        }
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "message": "Internal server error",
            "detail": "An unexpected error occurred"
        }
    )
