from datetime import datetime


class DataStoreManager:
    def __init__(self) -> None:
        pass

    def create_data_store(self, collection: any, data_store_id: str, data: dict):
        if not isinstance(data, dict):
            raise TypeError("Data must be a dictionary")
        if data.get("_id"):
            data.pop("_id")
        data["created_at"] = str(datetime.utcnow())
        data["data_store_id"] = data_store_id
        collection.update_one(
            {"data_store_id": data_store_id}, {"$set": data}, upsert=True
        )

    def update_data_store(self, collection: any, data_store_id: str, data: dict):
        if not isinstance(data, dict):
            raise TypeError("Data must be a dictionary")
        if data.get("_id"):
            data.pop("_id")
        data["updated_at"] = str(datetime.utcnow())
        collection.update_one(
            {"data_store_id": data_store_id}, {"$set": data}, upsert=True
        )

    def get_data_store(self, collection: any, data_store_id: str):
        data_store = collection.find_one({"data_store_id": data_store_id})
        if data_store:
            data_store["_id"] = str(data_store["_id"])
        return data_store
