from datetime import datetime


class RagStoreManager:
    def __init__(self) -> None:
        pass

    def create_rag_store(self, collection: any, rag_store_id: str, rag: dict):
        if not isinstance(rag, dict):
            raise TypeError("Rag must be a dictionary")
        if rag.get("_id"):
            rag.pop("_id")
        rag["created_at"] = str(datetime.utcnow())
        rag["rag_store_id"] = rag_store_id
        collection.update_one(
            {"rag_store_id": int(rag_store_id)}, {"$set": rag}, upsert=True
        )

    def update_rag_store(self, collection: any, rag_store_id: str, rag: dict):
        if not isinstance(rag, dict):
            raise TypeError("Rag must be a dictionary")
        if rag.get("_id"):
            rag.pop("_id")
        rag["updated_at"] = str(datetime.utcnow())
        collection.update_one(
            {"rag_store_id": int(rag_store_id)}, {"$set": rag}, upsert=True
        )

    def get_rag_store(self, collection: any, rag_store_id: str):
        rag_store = collection.find_one({"rag_store_id": int(rag_store_id)})
        if rag_store:
            rag_store["_id"] = str(rag_store["_id"])
        return rag_store
