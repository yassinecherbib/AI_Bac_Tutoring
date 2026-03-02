"""
Admin endpoints for RAG data management — ingest BAC markdown files into Pinecone.
"""

from fastapi import APIRouter, Depends, UploadFile, File, Form
from app.utils.auth import require_admin
from app.services.data_ingestion import ingest_markdown_to_pinecone

router = APIRouter()


@router.post("/ingest-markdown")
async def ingest_bac_markdown(
    year: int = Form(...),
    session: str = Form("PRINCIPALE"),
    file: UploadFile = File(...),
    _admin: dict = Depends(require_admin),
):
    """
    Upload a BAC markdown file and ingest it into Pinecone.
    Admin only.
    """
    content = (await file.read()).decode("utf-8")
    result = await ingest_markdown_to_pinecone(content, year, session)
    return result


@router.post("/ingest-text")
async def ingest_bac_text(
    year: int = Form(...),
    session: str = Form("PRINCIPALE"),
    content: str = Form(...),
    _admin: dict = Depends(require_admin),
):
    """
    Submit raw markdown text for ingestion into Pinecone.
    Admin only.
    """
    result = await ingest_markdown_to_pinecone(content, year, session)
    return result
