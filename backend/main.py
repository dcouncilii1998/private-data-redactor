import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from redactor import redact

origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app = FastAPI(title="Private Data Redactor")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["POST"],
    allow_headers=["*"],
)


class RedactRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)


@app.post("/redact")
def redact_text(request: RedactRequest):
    return {"segments": redact(request.text)}