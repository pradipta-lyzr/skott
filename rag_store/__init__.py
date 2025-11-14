from rag_store.manager import RagStoreManager
from rag_store.service import RagStoreService

rag_store_manager = RagStoreManager()
rag_store_service = RagStoreService(rag_store_manager)
