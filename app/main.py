import logging
import time
from collections import defaultdict, deque

from fastapi import FastAPI, File, HTTPException, Query, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

from app import db
from app.excel import build_workbook
from app.pipeline import parse_message
from app.schema import TransactionRecord

log = logging.getLogger("kharvo")
app = FastAPI(title="Kharvo", description="Indian bank and UPI SMS to structured transactions.", version="1.0.0")

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
MAX_UPLOAD_BYTES = 1_000_000
RATE_LIMIT = 30            # requests
RATE_WINDOW = 60           # seconds, per IP
_hits = defaultdict(deque)


@app.middleware("http")
async def rate_limit(request: Request, call_next):
    if request.url.path not in ("/health", "/docs", "/openapi.json"):
        ip = request.client.host if request.client else "unknown"
        now = time.time()
        hits = _hits[ip]
        while hits and now - hits[0] > RATE_WINDOW:
            hits.popleft()
        if len(hits) >= RATE_LIMIT:
            return JSONResponse(status_code=429, content={"detail": "Too many requests, slow down."})
        hits.append(now)
    return await call_next(request)


@app.exception_handler(Exception)
async def never_500(request: Request, exc: Exception):
    log.exception("unhandled error")
    return JSONResponse(status_code=502, content={"detail": "Something went wrong, try again."})


@app.get("/health")
def health():
    return {"status": "ok"}


class ParseRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


class BatchRequest(BaseModel):
    texts: list[str] = Field(min_length=1, max_length=50)


def _parse_or_502(text):
    try:
        return parse_message(text)
    except Exception:
        raise HTTPException(status_code=502, detail="LLM failed, try again")


def _parse_or_review(text):
    """For batches and files: one unreadable SMS must not fail the whole request."""
    try:
        return parse_message(text)
    except Exception:
        return TransactionRecord(is_transaction=False, source="llm", needs_review=True)


@app.post("/parse", response_model=TransactionRecord)
def parse(req: ParseRequest):
    if not req.text.strip():
        raise HTTPException(status_code=422, detail="Text is empty.")
    return _parse_or_502(req.text)


@app.post("/parse-batch", response_model=list[TransactionRecord])
def parse_batch(req: BatchRequest):
    if any(not t.strip() or len(t) > 1000 for t in req.texts):
        raise HTTPException(status_code=422, detail="Each text must be 1 to 1000 characters.")
    records = [_parse_or_review(t) for t in req.texts]
    db.save(records)
    return records


@app.get("/summary")
def summary(month: str = Query(pattern=r"^\d{4}-\d{2}$", description="YYYY-MM")):
    rows = db.summary(month)
    if not rows:
        raise HTTPException(status_code=404, detail="No data for that month.")
    return {"month": month, "totals": rows}


@app.post("/upload", response_class=Response,
          responses={200: {"content": {XLSX: {}}, "description": "Excel file"}})
async def upload(file: UploadFile = File(..., description="A .txt file, one SMS per line")):
    """Upload a .txt of SMS (one per line) and get back an Excel sheet."""
    if not (file.filename or "").lower().endswith(".txt"):
        raise HTTPException(422, "Please upload a .txt file.")
    raw = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(422, "File is over 1 MB.")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(422, "File must be UTF-8 text.")
    lines = [line.strip() for line in text.splitlines() if 0 < len(line.strip()) <= 1000]
    if not lines:
        raise HTTPException(422, "No messages found in the file.")
    rows = [(line, _parse_or_review(line)) for line in lines]
    return Response(content=build_workbook(rows), media_type=XLSX,
                    headers={"Content-Disposition": 'attachment; filename="kharvo.xlsx"'})
