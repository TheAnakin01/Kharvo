import FastAPI from fastapi
app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}