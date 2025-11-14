from image_store.manager import ImageStoreManager
from image_store.service import ImageStoreService
from image_store.image_service import ImageService

image_store_manager = ImageStoreManager()
image_store_service = ImageStoreService(image_store_manager)
image_service = ImageService()
