import os

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from reader import read_document
from redactor import redact

MAX_CHARS = 100_000
MAX_FILE_BYTES = 5 * 1024 * 1024

origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app = FastAPI(title="Private Data Redactor")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["POST"],
    allow_headers=["*"],
)


class RedactRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)


@app.post("/redact")
def redact_text(request: RedactRequest):
    return {"segments": redact(request.text)}


@app.post("/extract")
def extract_text(file: UploadFile):
    data = file.file.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(400, "The file is larger than 5 MB.")

    try:
        text = read_document(file.filename or "", data)
    except Exception:
        raise HTTPException(400, "That file could not be read.")

    if not text:
        raise HTTPException(400, "No text found. Scanned files are not supported.")
    if len(text) > MAX_CHARS:
        raise HTTPException(400, "The document is too long. The limit is 100,000 characters.")
    return {"text": text}