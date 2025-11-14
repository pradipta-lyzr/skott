from posts.manager import PostManager
from posts.service import PostService

post_manager = PostManager()

post_service = PostService(post_manager=post_manager)
