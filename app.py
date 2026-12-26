"""The check as a web page: uvicorn app:app, then open http://127.0.0.1:8000"""
import json

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from check import check

app = FastAPI(title="source-check")


class Article(BaseModel):
    url: str = Field("", max_length=2000)
    html: str | None = Field(None, max_length=2_000_000)  # a draft that isn't online yet


@app.get("/")
def page():
    return FileResponse("page.html")


@app.post("/check")
def run(a: Article):
    def lines():
        try:
            for event in check(a.url, a.html.encode() if a.html else None):
                yield json.dumps(event, ensure_ascii=False) + "\n"
        except Exception as e:  # the stream has already answered 200, so the reason has to travel inside it
            yield json.dumps({"type": "error", "why": str(e)[:200]}) + "\n"
    return StreamingResponse(lines(), media_type="application/x-ndjson")
