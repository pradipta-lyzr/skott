from datetime import datetime

class ImageStoreManager:
    def __init__(self) -> None:
        pass

    def create_image_store(self, collection: any, image_store_id: str, data: dict):
        if not isinstance(data, dict):
            raise TypeError("Data must be a dictionary")
        if data.get("_id"):
            data.pop("_id")
        data["created_at"] = str(datetime.utcnow())
        data["image_store_id"] = image_store_id
        collection.update_one(
            {"image_store_id": image_store_id}, {"$set": data}, upsert=True
        )

    def update_image_store(self, collection: any, image_store_id: str, data: dict):
        if not isinstance(data, dict):
            raise TypeError("Data must be a dictionary")
        if data.get("_id"):
            data.pop("_id")
        data["updated_at"] = str(datetime.utcnow())
        collection.update_one(
            {"image_store_id": int(image_store_id)}, {"$set": data}, upsert=True
        )

    def get_image_store(self, collection: any, image_store_id: str):
        image_store = collection.find_one({"image_store_id": int(image_store_id)})
        if image_store:
            image_store["_id"] = str(image_store["_id"])
        return image_store

    def delete_image_store(self, collection: any, image_store_id: str):
        result = collection.delete_one({"image_store_id": int(image_store_id)})
        return result.deleted_count

    def update_image_store_data(self, collection: any, image_store_id: str, data: dict):
        collection.update_one({"image_store_id": int(image_store_id)}, {"$set": {"data": data}})
