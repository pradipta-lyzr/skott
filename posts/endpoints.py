import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Form, HTTPException

from agents import agent_service
from agents.service import chat_with_agent
from integrations import integration_service
from posts import post_service
from posts.model import (
    RegeneratePostModel,
    StatusEnum,
    UpdatePostModel,
)
from projects import project_service
from rag_store import rag_store_service
from utils import settings


router = APIRouter(prefix="/v1/posts")


@router.post("/", status_code=201)
async def generate_post_endpoint(
    project_id: str = Form(...),
    topic_id: str = Form(...),
):

    project_service.get_project(project_id=project_id)

    topic_json = project_service.get_topic(topic_id=topic_id, project_id=project_id)

    topic = topic_json['text']
    context = topic_json['context']

    print(f"Generating for project id: {project_id}, Topic {topic}, Context {context}")

    scratchpad_id = rag_store_service.create_rag_store(
        project_id=str(uuid.uuid4()),
        collection=settings.db[settings.rag_stores_collection_name],
        rag_store={"sources": [{"source": ""}]},
        top_k=5,
    )

    integrations = integration_service.get_active_project_integrations(
        project_id=project_id
    )

    if len(integrations) == 0:
        return {"msg": "No Integrations Found"}

    post_draft = await agent_service.create_blog_draft(
        project_id=project_id,
        project_service=project_service,
        scratchpad_id=scratchpad_id,
        topic_json=topic_json,
        post_service=post_service
    )

    created_posts = []
    for platform in integrations:
        post = {
            "topic": topic,
            "context": context,
            "status": StatusEnum.IN_REVIEW.value,
            "scratchpad_id": scratchpad_id,
            "platform": platform["platform"],
            "integration_id": platform["integration_id"],
            **post_draft,
        }

        post_id = post_service.create_post(
            settings.db[f"posts-{project_id}"], post=post
        )

        created_posts.append(post_id)

    return {"msg": "Post added successfully", "created": True, "posts": created_posts}


@router.get("/{project_id}")
async def get_posts_endpoint(project_id, page: int = 1, page_size: int = 10, status: Optional[str] = None):
    """Retrieve a paginated list of posts.""" 

    posts = post_service.post_manager.get_posts(
        collection=settings.db[f"posts-{project_id}"],
        page=page,
        page_size=page_size,
        status=status
    )
    return posts


@router.get("/{project_id}/{post_id}")
async def get_post_endpoint(project_id: str, post_id: str):
    post = post_service.post_manager.get_post(
        settings.db[f"posts-{project_id}"], post_id
    )
    return post


@router.put("/{project_id}/{post_id}")
async def update_post_endpoint(project_id: str, post_id: str, data: UpdatePostModel):
    post = post_service.post_manager.update_post(
        collection=settings.db[f"posts-{project_id}"],
        post_id=post_id,
        data=data.model_dump(),
    )
    return post


@router.post("/regenerate/{project_id}/{post_id}", status_code=200)
async def regenerate_endpoint(
    project_id: str,
    post_id:str,
    data: RegeneratePostModel,
):

    project = project_service.get_project(project_id=project_id)
    prompt = f"precious blog: {data.blog} \n\n feedback: {data.feedback}"
    
    post = post_service.get_post(settings.db[f"posts-{project_id}"], post_id)
    
    blogs = post["blog"]
    
    response = chat_with_agent(
        agent_service.agent_factory_url,
        "default_user",
        project["regeneration_agent_id"],
        str(uuid.uuid4()),
        prompt,
    )
    if response:
        response_text = response.get("response", "")
        blog = [{"content": response_text, "created_at": str(datetime.utcnow())}]
        post_service.post_manager.update_field(settings.db[f"posts-{project_id}"],post_id,"blog",blog+blogs)
        return response_text


@router.delete("/{project_id}/{post_id}", status_code=200)
async def delete_post_endpoint(project_id: str, post_id: str):
    result = post_service.delete_post(
        collection=settings.db[f"posts-{project_id}"], post_id=post_id
    )
    if not result:
        raise HTTPException(status_code=404, detail="Post not found or not deleted")
    return {"msg": "Post deleted successfully", "deleted": True}


@router.post("/publish/{project_id}", status_code=200)
async def post_blogs(project_id: str):
    project = project_service.get_project(project_id=project_id)
    posts = await get_posts_endpoint(project_id=project_id, page=1, page_size=500)
    response_data = []
    for post in posts:
        if post["status"] == StatusEnum.APPROVE.value:
            data = integration_service.post_blog(
                integration_id=post["integration_id"], post_data=post
            )
            
            if data:

                post_service.add_fields(
                    collection=settings.db[f"posts-{project_id}"],
                    post_id=post["post_id"],
                    fields=data,
                )
                post_service.update_field(
                    post_collection=settings.db[f"posts-{project_id}"],
                    post_id=post["post_id"],
                    field_name="status",
                    value="published",
                )

                response_data.append({"post_id": post["post_id"], **data}) 

    return {"processed_posts": response_data}
