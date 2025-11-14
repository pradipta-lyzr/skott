import json
import os
import uuid
import boto3
from urllib.parse import urlparse

from image_store.manager import ImageStoreManager
from rag_store.service import (
    create_and_configure_rag,
    get_rag_configuration,
    parse_text,
    train_rag_system,
)
from utils import settings

import os
from qdrant_client import QdrantClient
from qdrant_client.http.models import Filter, PointIdsList


class ImageStoreService:
    def __init__(self, image_store_manager: ImageStoreManager):
        self.image_store_manager = image_store_manager
        self.s3_client = boto3.client(
            "s3",
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY"),
            aws_secret_access_key=os.getenv("AWS_SECRET_KEY"),
            region_name=os.getenv("AWS_REGION"),
        )

    def create_image_store(
        self, collection: any, image_store: dict, project_id: str
    ) -> str:
        if not isinstance(image_store, dict):
            raise TypeError("Image store must be a dictionary")

        image_store_id = create_and_configure_rag(
            index_name=f"image-{project_id}", top_k=10
        )

        self.image_store_manager.create_image_store(
            collection, image_store_id, image_store
        )
        return image_store_id

    def update_image_store(self, image_store_id: str, data: dict):
        if not isinstance(data, dict):
            raise TypeError("Data must be a dictionary")
        self.image_store_manager.update_image_store(
            settings.db[settings.image_stores_collection_name], image_store_id, data
        )

    def get_image_store(self, image_store_id: int):
        return self.image_store_manager.get_image_store(
            settings.db[settings.image_stores_collection_name], image_store_id
        )

    def delete_image_store(self, image_store_id: str):
        image_store = self.get_image_store(image_store_id)
        if not image_store:
            return 0

        for data_point in image_store.get("data", []):
            self.delete_image_from_s3(data_point["url"])

        return self.image_store_manager.delete_image_store(
            settings.db[settings.image_stores_collection_name], image_store_id
        )

    async def upload_image_to_rag(self, image_rag_store_id, url, description):

        text_sources = {
            "text": description,
            "source": url,
        }
        response = await parse_text(text_sources=[text_sources])
        documents = response["documents"]

        await train_rag_system(image_rag_store_id, documents)

    async def delete_image_from_rag(self, image_rag_store_id: str, image_url: str):
        try:

            rag_configuration = await get_rag_configuration(image_rag_store_id)

            client: QdrantClient = QdrantClient(
                host=settings.qdrant_db_host, port=int(settings.qdrant_db_port)
            )

            records = client.scroll(
                collection_name=rag_configuration["vector_store_config"]["params"]["index_name"],
                scroll_filter=Filter(),
                with_payload=True,
            )

            for rcd in records[0]:
                if rcd.payload.get("source") == image_url:
                    client.delete(
                        collection_name=rag_configuration["vector_store_config"]["params"]["index_name"],
                        points_selector=PointIdsList(
                            points=[rcd.id],
                        ),
                    )
                    print(f"Deleted record with ID {rcd.id} for URL {image_url}")
                    return {"message": "Image deleted successfully from RAG"}

            print(f"No record found for URL {image_url}")
            return {"message": "No record found for the given URL"}

        except Exception as e:
            print(f"An error occurred: {e}")
            return {
                "message": "An error occurred while deleting the image",
                "error": str(e),
            }

    def upload_image_to_s3(self, image_file, file_name):
        bucket_name = settings.s3_bucket_name
        self.s3_client.upload_fileobj(image_file, bucket_name, file_name)
        return f"https://{bucket_name}.s3.amazonaws.com/{file_name}"

    def delete_image_from_s3(self, image_url):
        parsed_url = urlparse(image_url)
        bucket_name = parsed_url.netloc.split(".")[0]
        key = parsed_url.path.lstrip("/")
        self.s3_client.delete_object(Bucket=bucket_name, Key=key)

    async def delete_image_from_store(self, image_store_id: str, image_url: str):
        image_store = self.get_image_store(image_store_id)
        if not image_store:
            return 0

        # Remove image data from the store
        updated_data = [
            data for data in image_store.get("data", []) if data["url"] != image_url
        ]
        self.image_store_manager.update_image_store_data(
            settings.db[settings.image_stores_collection_name],
            image_store_id,
            updated_data,
        )

        # Delete image from S3
        self.delete_image_from_s3(image_url)

        await self.delete_image_from_rag(
            image_rag_store_id=image_store_id, image_url=image_url
        )
        return 1
