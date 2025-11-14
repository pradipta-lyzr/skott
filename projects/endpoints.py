from typing import List
from fastapi import APIRouter, HTTPException, Query

from integrations.model import IntegrationModel
from projects import project_service
from integrations import integration_service
from projects.model import TopicModel, UpdateProjectModel

router = APIRouter(prefix="/v1/projects")


@router.post("/", status_code=201)
async def create_project(name: str, org: str):
    project_id = project_service.create_project(name=name, org=org)
    return {"detail": "Project created successfully", "project_id": project_id}


@router.put("/{project_id}", status_code=200)
async def update_project(project_id: str, data: UpdateProjectModel):
    project_service.update_project(project_id=project_id, data=data.model_dump())
    return {"detail": "Project updated successfully"}


@router.get("/agents", status_code=200)
async def update_project_agents():
    projects = project_service.project_manager.get_all_projects()
    for i in range(len(projects)):
        project_id = projects[i]["project_id"]
        await project_service.update_project_agents(project_id=project_id, project_service=project_service)
    return {"detail": "Project Agents updated successfully"}

@router.get("/all", status_code=200)
async def get_all_projects():
    projects = project_service.project_manager.get_all_projects()
    for i in range(len(projects)):
        print(projects[i]["project_id"])

    return {"projects": projects}


@router.get("/{project_id}", status_code=200)
async def get_project(project_id: str):
    project = project_service.project_manager.get_project(project_id=project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("/org/{org}", status_code=200)
async def get_projects_by_org(org: str):
    projects = project_service.get_projects_by_org(org=org)
    return {"projects": projects}


@router.post("/{project_id}/topics", status_code=201)
async def add_topic(project_id: str, topic: TopicModel):
    try:
        project_service.add_topic(project_id, topic)
        return {"detail": "Topic added successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{project_id}/topics/{topic_id}", status_code=200)
async def update_topic(project_id: str, topic_id: str, topic: TopicModel):
    try:
        project_service.update_topic(project_id, topic_id, topic)
        return {"detail": "Topic updated successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{project_id}/topics/{topic_id}", status_code=200)
async def delete_topic(project_id: str, topic_id: str):
    try:
        project_service.delete_topic(project_id, topic_id)
        return {"detail": "Topic deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{project_id}/topics", status_code=200)
async def get_paginated_topics(
    project_id: str,
    page: int = Query(1, description="Page number"),
    limit: int = Query(10, description="Maximum number of topics to return"),
):
    try:
        topics = project_service.get_paginated_topics(project_id, page, limit)
        return {"topics": topics}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/projects/{project_id}/integrations", response_model=List[IntegrationModel]
)
async def get_project_integrations(project_id: str):
    integrations = integration_service.get_project_integrations(project_id)
    return integrations
