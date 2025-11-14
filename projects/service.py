import uuid
from datetime import datetime
from typing import Dict, List

from agents.service import AgentService
from image_store import image_store_service
from integrations import integration_service
from projects.manager import ProjectManager
from projects.model import TopicModel
from rag_store import RagStoreService
from utils import settings


class ProjectService:
    def __init__(
        self,
        project_manager: ProjectManager,
        agent_service: AgentService,
        rag_store_service: RagStoreService,
    ):
        self.project_manager = project_manager
        self.agent_service = agent_service
        self.rag_store_service = rag_store_service

    def create_project(self, name: str, org: str) -> str:
        project_id = str(uuid.uuid4())

        rag_id = self.rag_store_service.create_rag_store(
            project_id=project_id,
            collection=settings.db[settings.rag_stores_collection_name],
            rag_store={"sources": [{"source": ""}]},
        )

        image_store_id = image_store_service.create_image_store(
            settings.db[settings.image_stores_collection_name],
            image_store={},
            project_id=project_id,
        )

        integration_service.init_integrations(project_id=project_id)

        agents = self.agent_service.create_storm_agents()
        print(agents)
        self.project_manager.save_project(
            project_id,
            {
                "name": name,
                "org": org,
                "topics": [],
                "rag_store": rag_id,
                "image_store": image_store_id,
                "human_in_loop": True,
                "post_limit": 2,
                "example_blogs": [],
                "instructions": "",
                "activate": True,
                "image_library": True,
                "external_image_providers": True,
                "ai_image_providers": True,
                **agents,
            },
        )

        return project_id

    def update_project(self, project_id: str, data: dict):
        self.project_manager.save_project(project_id, data)
        return project_id

    async def update_project_agents(self, project_id: str,project_service):
        await self.agent_service.update_project_agents(project_id=project_id,project_service=project_service)        
        return project_id
    
    def get_projects_by_org(self, org: str) -> list:
        return self.project_manager.get_projects_by_org(org)

    def get_project(self, project_id: str) -> dict:
        return self.project_manager.get_project(project_id)

    def get_topic(self, project_id: str, topic_id: str) -> Dict:
        project = self.get_project(project_id)
        for topic in project.get("topics", []):
            if topic["topic_id"] == topic_id:
                return topic
        raise ValueError("Topic not found")

    def add_topic(self, project_id: str, topic: TopicModel):
        project = self.get_project(project_id)
        topic.created_at = datetime.utcnow().isoformat()
        project["topics"].append(topic.dict())
        self.update_project(project_id, project)

    def update_topic(self, project_id: str, topic_id: str, topic: TopicModel):
        project = self.get_project(project_id)
        for i, t in enumerate(project["topics"]):
            if t["topic_id"] == topic_id:
                project["topics"][i] = topic.dict()
                self.update_project(project_id, project)
                return
        raise ValueError("Topic not found")

    def delete_topic(self, project_id: str, topic_id: str):
        project = self.get_project(project_id)
        project["topics"] = [t for t in project["topics"] if t["topic_id"] != topic_id]
        self.update_project(project_id, project)

    def get_paginated_topics(
        self, project_id: str, page: int, limit: int
    ) -> List[Dict]:
        project = self.get_project(project_id)
        topics = project.get("topics", [])
        start = (page - 1) * limit
        end = start + limit
        return topics[start:end]
