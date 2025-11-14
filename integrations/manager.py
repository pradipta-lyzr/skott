from datetime import datetime
from pymongo import collection


class IntegrationManager:
    def __init__(self):
        pass

    def save_integration(self, collection: collection.Collection, data: dict):
        data.pop("_id", None)
        data["created_at"] = str(datetime.utcnow())
        collection.update_one(
            {"integration_id": data["integration_id"]}, {"$set": data}, upsert=True
        )

    def get_integration(
        self, collection: collection.Collection, integration_id: str
    ) -> dict:
        integration = collection.find_one({"integration_id": integration_id})
        if integration and "_id" in integration:
            integration["_id"] = str(integration["_id"])
        return integration

    def update_integration(
        self, collection: collection.Collection, integration_id: str, data: dict
    ) -> bool:
        data.pop("_id", None)
        data["updated_at"] = str(datetime.utcnow())
        result = collection.update_one(
            {"integration_id": integration_id}, {"$set": data}
        )
        return result.modified_count > 0

    def delete_integration(
        self, collection: collection.Collection, integration_id: str
    ) -> bool:
        result = collection.delete_one({"integration_id": integration_id})
        return result.deleted_count > 0

    def toggle_integration(
        self, collection: collection.Collection, integration_id: str, enable: bool
    ) -> bool:
        result = collection.update_one(
            {"integration_id": integration_id},
            {"$set": {"enabled": enable, "updated_at": str(datetime.utcnow())}},
        )
        return result.modified_count > 0

    def get_integrations_by_project(
        self, collection: collection.Collection, project_id: str
    ) -> list:
        cursor = collection.find({"project_id": project_id})
        integrations = list(cursor)
        for integration in integrations:
            if "_id" in integration:
                integration["_id"] = str(integration["_id"])
        return integrations

    def get_active_integrations_by_project(
        self, collection: collection.Collection, project_id: str
    ) -> list:
        cursor = collection.find({"project_id": project_id, "enabled": True})
        integrations = list(cursor)
        for integration in integrations:
            if "_id" in integration:
                integration["_id"] = str(integration["_id"])
        return integrations
