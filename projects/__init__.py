from agents import agent_service
from rag_store import rag_store_service
from projects.manager import ProjectManager
from projects.service import ProjectService
from utils import settings

project_manager = ProjectManager(
    collection=settings.db[settings.projects_collection_name]
)

project_service = ProjectService(
    project_manager=project_manager,
    rag_store_service=rag_store_service,
    agent_service=agent_service,
)
