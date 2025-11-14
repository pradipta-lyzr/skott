from integrations.manager import IntegrationManager
from integrations.service import IntegrationService
from utils import settings

integration_manager = IntegrationManager()

integration_service = IntegrationService(
    settings.db[settings.integrations_collection_name],
    manager=integration_manager,
)
