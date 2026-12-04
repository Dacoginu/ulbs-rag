import os
from datetime import datetime

import psycopg
from psycopg.rows import dict_row
from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field, HttpUrl

DATABASE_URL = os.environ["DATABASE_URL"]
app = FastAPI(title="ulbs-rag")


async def get_conn():
    async with await psycopg.AsyncConnection.connect(DATABASE_URL, row_factory=dict_row) as conn:
        yield conn  # commit automat la ieșire, rollback la excepție


class DocumentIn(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    source_url: HttpUrl | None = None


class DocumentOut(DocumentIn):
    id: int
    created_at: datetime


@app.get("/health")
async def health(conn: psycopg.AsyncConnection = Depends(get_conn)) -> dict[str, str]:
    await conn.execute("SELECT 1")
    return {"status": "ok", "db": "ok"}


@app.post("/documents", status_code=201)
async def create_document(doc: DocumentIn, conn: psycopg.AsyncConnection = Depends(get_conn)) -> DocumentOut:
    cur = await conn.execute(
        "INSERT INTO documents (title, source_url) VALUES (%s, %s) "
        "RETURNING id, title, source_url, created_at",
        (doc.title, str(doc.source_url) if doc.source_url else None),
    )
    return DocumentOut(**await cur.fetchone())


@app.get("/documents")
async def list_documents(conn: psycopg.AsyncConnection = Depends(get_conn)) -> list[DocumentOut]:
    cur = await conn.execute("SELECT id, title, source_url, created_at FROM documents ORDER BY id")
    return [DocumentOut(**row) for row in await cur.fetchall()]