import uuid

from pymongo.collection import Collection

from integrations.manager import IntegrationManager
from integrations.model import IntegrationModel, IntegrationRequest, PlatformEnum
from integrations.providers.medium.index import post_to_medium_


class IntegrationService:
    def __init__(self, collection: Collection, manager: IntegrationManager):
        self.manager = manager
        self.collection = collection

    def create_integration(self, integration_data: IntegrationRequest) -> dict:
        integration_id = str(uuid.uuid4())
        
        integration = IntegrationModel(
            integration_id=integration_id, **integration_data.model_dump()
        )
        self.manager.save_integration(self.collection, integration.model_dump())
        return integration.model_dump()

    def get_integration(self, integration_id: str) -> dict:
        return self.manager.get_integration(self.collection, integration_id)

    def update_integration(self, integration_id: str, data: dict) -> bool:
        return self.manager.update_integration(self.collection, integration_id, data)

    def delete_integration(self, integration_id: str) -> bool:
        return self.manager.delete_integration(self.collection, integration_id)

    def toggle_integration(self, integration_id: str, enable: bool) -> bool:
        return self.manager.toggle_integration(self.collection, integration_id, enable)

    def get_project_integrations(self, project_id: str) -> list:
        return self.manager.get_integrations_by_project(self.collection, project_id)


    def get_active_project_integrations(self, project_id: str) -> list:
        return self.manager.get_active_integrations_by_project(self.collection,project_id)

    def post_blog(self, integration_id: str, post_data: dict) -> dict:
        integration = self.get_integration(integration_id=integration_id)
        print(f"Integration fetched: {integration}") 
        if integration["enabled"] is True and integration["auto_publish"] is True:
            if integration["platform"] == PlatformEnum.medium.value:
                return post_to_medium_(integration["config"]["token"], post_data["blog_title"], post_data["blog"][0]["content"])


    def init_integrations(self, project_id: str):
        medium = IntegrationRequest(project_id=project_id, platform=PlatformEnum.medium, config={"token":" "})
        self.create_integration(medium)        