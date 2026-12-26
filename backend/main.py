
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from scanner import scan_website, validate_public_url


# -----------------------------------------
# AccessLens AI - Main Backend
# -----------------------------------------

app = FastAPI(
    title="AccessLens AI",
    description=(
        "AI-Powered Digital Accessibility "
        "Detection and Improvement Platform"
    ),
    version="0.2.0"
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
# Website Scan Request Model
# -----------------------------------------

class ScanRequest(BaseModel):

    url: str = Field(
        ...,
        min_length=8,
        max_length=2048,
        description="Public website URL to scan"
    )


# -----------------------------------------
# Homepage Endpoint
# -----------------------------------------

@app.get("/")
async def home():

    return {
        "message": "Welcome to AccessLens AI!",
        "project": "AI-Powered Website Accessibility Platform",
        "version": "0.2.0",
        "documentation": "/docs",
        "health_check": "/api/health"
    }


# -----------------------------------------
# Health Check Endpoint
# -----------------------------------------

@app.get("/api/health")
async def health_check():

    return {
        "status": "ok",
        "project": "AccessLens AI",
        "message": "Backend is running successfully!",
        "version": "0.2.0"
    }


# -----------------------------------------
# Website Scanning Endpoint
# -----------------------------------------

@app.post("/api/scan")
async def website_scan(request: ScanRequest):

    try:

        validate_public_url(request.url)

        result = await scan_website(request.url)

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=502,
            detail=(
                "Website scanning failed. "
                "Check whether the public website is accessible "
                "and try again."
            )
        )
