from fastapi import (
    APIRouter,
    HTTPException,
)

from agents import agent_service
from agents.model import UpdateAgentModel
from projects import project_service

router = APIRouter(prefix="/v1/agents")


@router.get("/{agent_id}", status_code=200)
async def get_agent(agent_id: str):
    agent = agent_service.get_agent(agent_id=agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@router.put("/{agent_id}", status_code=200)
async def update_agent(agent_id: str, data: UpdateAgentModel):
    agent_service.update_agent(agent_id=agent_id, data=data.model_dump())
    return {"detail": "Agent updated successfully"}

