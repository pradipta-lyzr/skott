from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from image_store import image_store_service


router = APIRouter(prefix="/v1/image_stores")


@router.get("/{image_store_id}", response_model=Optional[dict])
async def get_image_store_endpoint(image_store_id: int):
    image_store = image_store_service.get_image_store(image_store_id)
    if image_store is None:
        raise HTTPException(status_code=404, detail="Image store not found")
    return image_store


@router.post("/upload-image/")
async def upload_image(
    image_store_id: str, file: UploadFile = File(...), description: str = Form(...)
):
    if file.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only JPEG and PNG files are allowed.",
        )

    try:
        file_name = f"{image_store_id}/{file.filename}"
        file_url = image_store_service.upload_image_to_s3(file.file, file_name)
        data_point = {
            "url": file_url,
            "description": description,
            "file_name": file.filename,
        }

        await image_store_service.upload_image_to_rag(
            image_store_id, url=file_url, description=description
        )

        existing_image_store = image_store_service.get_image_store(image_store_id)
        if existing_image_store:
            if "data" not in existing_image_store:
                existing_image_store["data"] = []
            existing_image_store["data"].append(data_point)
            image_store_service.update_image_store(
                image_store_id,
                existing_image_store,
            )
            return {"detail": "Image uploaded successfully"}
        else:
            raise HTTPException(status_code=404, detail="Image store not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/delete-image/", response_model=dict)
async def delete_image_from_store_endpoint(image_store_id: str, image_url: str):

    deleted_count = await image_store_service.delete_image_from_store(
        image_store_id, image_url
    )
    if deleted_count == 0:
        raise HTTPException(status_code=404, detail="Image or image store not found")
    return {"message": "Image deleted successfully from image store and S3"}
