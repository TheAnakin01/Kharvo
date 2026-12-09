from fastapi import FastAPI
from pydantic import BaseModel, Field
from app.llm import llm_parse
from fastapi import FastAPI, HTTPException

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

class ParseRequest(BaseModel):
    text : str = Field(min_length=1, max_length=1000)

@app.post("/parse")
def parse(req: ParseRequest):
    try:
        record = llm_parse(req.text)
    except Exception:
        raise HTTPException(status_code=502, detail="LLM failed, try again")
    if record is None:
        raise HTTPException(status_code=502, detail="LLM failed, try again")
    return record
