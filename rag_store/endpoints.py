from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from rag_store import rag_store_service
from rag_store.model import UpdateRagStore
from rag_store.service import (
    parse_docx,
    parse_pdf,
    parse_txt,
    parse_youtube,
    train_rag_system,
)

router = APIRouter(prefix="/v1/rag_stores")


@router.get("/{rag_store_id}", response_model=Optional[dict])
async def get_rag_store_endpoint(rag_store_id: str):

    rag_store = rag_store_service.get_rag_store(rag_store_id)
    print(rag_store)
    if rag_store is None:
        raise HTTPException(status_code=404, detail="Rag store not found")
    return rag_store


@router.post("/uploadfile/")
async def uploadfile(
    files: List[UploadFile] = File(...),
    rag_store_id: int = Form(...),
):
    documents = []
    for file in files:
        if file.content_type == "application/pdf":
            response = await parse_pdf(file, "llmsherpa")
        elif (
            file.content_type
            == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        ):
            response = await parse_docx(file, "docx2txt")
        elif file.content_type == "text/plain":
            response = await parse_txt(file, "simple")
        else:
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only PDFs, DOCX, and TXT files are allowed.",
            )

        documents.extend(response["documents"])

    try:
        sources = [{"source": file.filename} for file in files]

        await train_rag_system(rag_store_id, documents)

        existing_rag_store = rag_store_service.get_rag_store(rag_store_id)
        if existing_rag_store:
            if "rag" not in existing_rag_store:
                existing_rag_store["rag"] = []
            existing_rag_store["rag"].extend(sources)
            rag_store_service.update_rag_store(
                rag_store_id,
                existing_rag_store,
            )
            return {"detail": "Files uploaded successfully"}
        else:
            raise HTTPException(status_code=404, detail="Rag store not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload-youtube/")
async def upload_youtube(rag_store_id: str, youtube_url: str = Form(...)):

    response = await parse_youtube([youtube_url])
    documents = response["documents"]

    try:
        sources = {"source": youtube_url}

        await train_rag_system(rag_store_id, documents)

        existing_rag_store = rag_store_service.get_rag_store(rag_store_id)
        if existing_rag_store:
            if "rag" not in existing_rag_store:
                existing_rag_store["rag"] = []
            existing_rag_store["rag"].append(sources)
            rag_store_service.update_rag_store(
                rag_store_id,
                existing_rag_store,
            )
            return {"detail": "File uploaded successfully"}
        else:
            raise HTTPException(status_code=404, detail="Rag store not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
