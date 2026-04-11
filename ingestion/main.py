# D:/HSARN/hsarn_inputv1/ingestion/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.route import sensors # Import your sensors router
from .api.route import world_model # Import your new world_model router

app = FastAPI(
    title="HSARN Ingestion API",
    description="API for ingesting sensor data and managing system components.",
    version="0.1.0",
)

# Configure CORS (Cross-Origin Resource Sharing)
# This is crucial for your frontend (prototype2.html) to be able to make requests to this backend.
# In a production environment, you should restrict allow_origins to only your frontend's domain.
origins = [
    "http://localhost",
    "http://localhost:8000", # Adjust if your frontend is served from a different port
    "null", # Allows requests from file:// (e.g., if you open prototype2.html directly in browser)
    "file://", # Explicitly allow file protocol
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for development. Be specific in production!
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods
    allow_headers=["*"],  # Allows all headers
)

# Include your API routers
app.include_router(sensors.router, prefix="/api")
app.include_router(world_model.router, prefix="/api") # Include the new world_model router

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "HSARN Ingestion API is running!"}
