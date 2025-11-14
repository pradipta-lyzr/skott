from fastapi import APIRouter, HTTPException, Query
from integrations.model import IntegrationModel, IntegrationRequest
from integrations import integration_service
from projects import project_service

router = APIRouter(prefix="/v1/integrations")


@router.post(
    "/integrations/",
)
async def create_integration(integration: IntegrationRequest):

    project_service.get_project(integration.project_id)

    result = integration_service.create_integration(integration)
    return result


@router.get(
    "/integrations/{integration_id}",
)
async def get_integration(integration_id: str):

    integration = integration_service.get_integration(integration_id)
    if not integration:
        return []
    return integration


@router.put(
    "/integrations/{integration_id}",
)
async def update_integration(integration_id: str, integration_data: IntegrationRequest):
    integration = integration_service.get_integration(integration_id)

    if not integration:
        raise HTTPException(status_code=404, detail="Integration not found")

    project_service.get_project(integration["project_id"])

    updated = integration_service.update_integration(
        integration_id, integration_data.dict()
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Integration update failed")
    return integration_data


@router.delete("/integrations/{integration_id}")
async def delete_integration(integration_id: str):
    integration = integration_service.get_integration(integration_id)

    if not integration:
        raise HTTPException(status_code=404, detail="Integration not found")
    deleted = integration_service.delete_integration(integration_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Integration delete failed")
    return {"detail": "Integration deleted successfully"}


@router.patch(
    "/integrations/{integration_id}/toggle",
)
async def toggle_integration_status(
    integration_id: str,
    enable: bool = Query(True, description="Enable or disable the integration"),
):

    integration = integration_service.get_integration(integration_id)

    if not integration:
        raise HTTPException(status_code=404, detail="Integration not found")

    success = integration_service.toggle_integration(integration_id, enable)
    if not success:
        raise HTTPException(
            status_code=404, detail="Failed to update integration status"
        )
    integration = integration_service.get_integration(integration_id)
    if not integration:
        raise HTTPException(
            status_code=404, detail="Integration not found after update"
        )
    return integration
