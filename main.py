from dotenv import load_dotenv

load_dotenv()
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agents.endpoints import router as agent_router
from posts.endpoints import router as post_router
from projects.endpoints import router as project_router
from rag_store.endpoints import router as rag_router
from image_store.endpoints import router as image_store_router
from integrations.endpoints import router as integrations_router
from migrations.endpoints import router as migrations_router

app = FastAPI()

app.include_router(agent_router, tags=["agents"])
app.include_router(project_router, tags=["projects"])
app.include_router(post_router, tags=["posts"])
app.include_router(rag_router, tags=["rag_store"])
app.include_router(image_store_router, tags=["image_store_router"])
app.include_router(integrations_router, tags=["integrations_router"])
app.include_router(migrations_router, tags=["migrations_router"])


origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", status_code=200)
@app.get("/health", status_code=200)
def root():
    return {"message": "OK"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8005, reload=True)
