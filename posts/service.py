from typing import Any, Dict, Optional
import uuid

from posts.manager import PostManager


class PostService:
    def __init__(self, post_manager: PostManager):
        self.post_manager = post_manager

    def create_post(self, collection: any, post: dict) -> str:
        post_id = str(uuid.uuid4())
        self.post_manager.save_post(collection, post_id, post)
        return post_id

    def get_post(self, collection: any, post_id: str) -> dict:
        return self.post_manager.get_post(collection, post_id)

    def update_post(self, collection: any, post_id: str, post: dict) -> bool:
        return self.post_manager.update_post(collection, post_id, post)

    def add_to_field(
            self, collection: any, post_id: str, key: str, additional_content: any
    ) -> bool:
        return self.post_manager.add_to_field(
            collection, post_id, key, additional_content
        )

    def update_field(self, post_collection, post_id, field_name, value):
        self.post_manager.update_field(post_collection, post_id, field_name, value)

    def add_field(
            self, collection: Any, post_id: str, field_name: str, field_value: Any
    ):
        self.post_manager.add_field(collection, post_id, field_name, field_value)

    def add_fields(self, collection: Any, post_id: str, fields: Dict[str, Any]) -> bool:
        success = True
        for field_name, field_value in fields.items():
            result = self.post_manager.add_field(collection, post_id, field_name, field_value)
            if not result:
                success = False
        return success

    def delete_post(self, collection: Any, post_id: str) -> bool:
        return self.post_manager.delete_post(collection, post_id)