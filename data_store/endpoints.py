from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from data_store import data_store_service
from data_store.model import UpdateDataStore
from data_store.service import (
    extract_text_from_docx,
    extract_text_from_pdf,
    extract_text_from_txt,
    extract_text_from_youtube,
)

router = APIRouter(prefix="/v1/data_stores")


@router.put("/{data_store_id}", response_model=dict)
async def update_data_store_endpoint(data_store_id: str, data_store: UpdateDataStore):
    data_store_dict = data_store.dict(exclude_unset=True)
    data_store_service.update_data_store(
        data_store_id,
        data_store_dict,
    )
    return {"message": "Data store updated successfully"}


@router.get("/{data_store_id}", response_model=Optional[dict])
async def get_data_store_endpoint(data_store_id: str):
    data_store = data_store_service.get_data_store(data_store_id)
    print(data_store)
    if data_store is None:
        raise HTTPException(status_code=404, detail="Data store not found")
    return data_store


@router.post("/upload-file/")
async def upload_file(data_store_id: str, file: UploadFile = File(...)):
    if file.content_type == "application/pdf":
        extract_text_function = extract_text_from_pdf
    elif (
            file.content_type
            == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ):
        extract_text_function = extract_text_from_docx
    elif file.content_type == "text/plain":
        extract_text_function = extract_text_from_txt
    else:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only PDFs, DOCX, and TXT files are allowed.",
        )

    try:
        file_text = extract_text_function(file.file)
        data_point = {"content": file_text, "source": file.filename}

        existing_data_store = data_store_service.get_data_store(data_store_id)
        if existing_data_store:
            if "data" not in existing_data_store:
                existing_data_store["data"] = []
            existing_data_store["data"].append(data_point)
            data_store_service.update_data_store(
                data_store_id,
                existing_data_store,
            )
            return {"detail": "File uploaded successfully"}
        else:
            raise HTTPException(status_code=404, detail="Data store not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload-youtube/")
async def upload_youtube(data_store_id: str, youtube_url: str = Form(...)):
    try:
        video_id = youtube_url.split("v=")[-1]
        transcript_text = extract_text_from_youtube(video_id)
        data_point = {"content": transcript_text, "source": youtube_url}

        existing_data_store = data_store_service.get_data_store(data_store_id)
        if existing_data_store:
            if "data" not in existing_data_store:
                existing_data_store["data"] = []
            existing_data_store["data"].append(data_point)
            data_store_service.update_data_store(
                data_store_id,
                existing_data_store,
            )
            return {"detail": "YouTube transcript uploaded successfully"}
        else:
            raise HTTPException(status_code=404, detail="Data store not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
