from data_store.manager import DataStoreManager
from data_store.service import DataStoreService

data_store_manager = DataStoreManager()
data_store_service = DataStoreService(data_store_manager)
