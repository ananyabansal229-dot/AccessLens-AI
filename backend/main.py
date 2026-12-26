
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


# -----------------------------------------
# AccessLens AI - Backend Foundation
# -----------------------------------------

app = FastAPI(
    title="AccessLens AI",
    description=(
        "AI-Powered Digital Accessibility "
        "Detection and Improvement Platform"
    ),
    version="0.1.0"
)


# -----------------------------------------
# CORS Configuration
# -----------------------------------------

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# -----------------------------------------
# Root Endpoint
# -----------------------------------------

@app.get("/")
async def home():

    return {
        "message": "Welcome to AccessLens AI!",
        "project": "AI-Powered Website Accessibility Platform",
        "version": "0.1.0",
        "documentation": "/docs",
        "health_check": "/api/health"
    }


# -----------------------------------------
# Backend Health Check
# -----------------------------------------

@app.get("/api/health")
async def health_check():

    return {
        "status": "ok",
        "project": "AccessLens AI",
        "message": "Backend is running successfully!",
        "version": "0.1.0"
    }
