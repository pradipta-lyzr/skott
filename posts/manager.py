from datetime import datetime
from typing import Any, Optional

from datetime import datetime
from typing import Any, Optional


class PostManager:
    def __init__(self) -> None:
        pass

    def save_post(self, collection: any, post_id: str, data: dict):
        data.pop("_id", None)
        data["created_at"] = str(datetime.utcnow())
        collection.update_one({"post_id": post_id}, {"$set": data}, upsert=True)

    def get_posts(self, collection: any, page: int, page_size: int,status: Optional[str] = None) -> list:
        """Retrieve a paginated list of posts."""
        skip = (page - 1) * page_size
        query = {}
        if status:
            query['status'] = status
        else:
            query['status'] = {"$ne": "deleted"}  # Exclude soft-deleted posts

        cursor = collection.find(query).skip(skip).limit(page_size)
        posts = list(cursor)

        for post in posts:
            if "_id" in post:
                post["_id"] = str(post["_id"])

        return posts

    def get_post(self, collection: any, post_id: str) -> dict:
        post = collection.find_one({"post_id": post_id, "status": {"$ne": "deleted"}})
        if post:
            post["_id"] = str(post["_id"])
        return post

    def update_post(self, collection: any, post_id: str, data: dict) -> bool:
        data.pop("_id", None)
        data["updated_at"] = str(datetime.utcnow())
        result = collection.update_one({"post_id": post_id}, {"$set": data})
        return result.modified_count > 0

    def add_to_field(self, collection: any, post_id: str, key: str, content: any) -> bool:
        update_data = {
            "$set": {"updated_at": str(datetime.utcnow())},
            "$push": {key: content},
        }
        result = collection.update_one({"post_id": post_id}, update_data)
        return result.modified_count > 0

    def update_field(self, post_collection, post_id, field_name, value):
        post_collection.update_one({"post_id": post_id}, {"$set": {field_name: value}})

    def add_field(self, collection: Any, post_id: str, field_name: str, field_value: Any) -> bool:
        update_data = {
            "$set": {
                field_name: field_value,
                "updated_at": str(datetime.utcnow())
            }
        }
        result = collection.update_one({"post_id": post_id}, update_data)
        return result.modified_count > 0

    def delete_post(self, collection: Any, post_id: str) -> bool:
        """Soft delete a post by marking its status as 'deleted'."""
        update_data = {
            "$set": {
                "status": "deleted",
                "deleted_at": str(datetime.utcnow()),
                "updated_at": str(datetime.utcnow())
            }
        }
        result = collection.update_one({"post_id": post_id}, update_data)
        return result.modified_count > 0
