import json
import os
from typing import Any, Dict, List

import httpx
# import apify_client
import requests
from fastapi import UploadFile

from rag_store.manager import RagStoreManager
from utils import settings

RAG_API_URL = os.getenv("RAG_API_URL")
TIMEOUT = 120   

async def get_rag_configuration(rag_id: int) -> Dict:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(
            f"{RAG_API_URL}rag/configurations/{rag_id}",
            headers={"accept": "application/json"},
        )
    response.raise_for_status()
    return response.json()


async def parse_pdf(file: UploadFile, data_parser: str) -> str:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"{RAG_API_URL}parse/pdf/",
            files={"file": (file.filename, file.file, file.content_type)},
            data={"data_parser": data_parser},
        )
    response.raise_for_status()
    return response.json()


async def parse_docx(file: UploadFile, data_parser: str) -> str:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"{RAG_API_URL}parse/docx/",
            files={"file": (file.filename, file.file, file.content_type)},
            data={"data_parser": data_parser},
        )
    response.raise_for_status()
    return response.json()


async def parse_txt(file: UploadFile, data_parser: str) -> str:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"{RAG_API_URL}parse/txt/",
            files={"file": (file.filename, file.file, file.content_type)},
            data={"data_parser": data_parser},
        )
    response.raise_for_status()
    return response.json()


async def parse_youtube(urls: str) -> str:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"{RAG_API_URL}parse/youtube/",
            headers={
                "accept": "application/json",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={"urls": urls},
        )
    response.raise_for_status()
    return response.json()


async def parse_text(text_sources: List[Dict[str, str]]) -> str:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"{RAG_API_URL}parse/text/",
            headers={
                "accept": "application/json",
                "Content-Type": "application/json",
            },
            json=text_sources,
        )
    response.raise_for_status()
    return response.json()


async def train_rag_system(rag_id: int, documents: List[Dict]) -> Dict:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(f"{RAG_API_URL}rag/train/{rag_id}", json=documents)
    response.raise_for_status()
    return response.json()


async def retrieve(rag_id: str, query: str) -> Dict[str, Any]:
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            response = await client.get(
                f"{RAG_API_URL}rag/retrieve/{rag_id}",
                params={"query": query},
                headers={"accept": "application/json"},
            )
        response.raise_for_status()
        return response.json()["results"]
    except Exception as e:
        pass
    return []


def create_and_configure_rag(index_name: str, top_k: int = 20):

    configuration = {
        "vector_store_config": {
            "type": "qdrant",
            "params": {
                "host": settings.qdrant_db_host,
                "port": settings.qdrant_db_port,
                "index_name": index_name,
            },
        },
        "embedding_config": {
            "provider": "openai",
            "params": {
                "model": "text-embedding-ada-002",
                "api_key": settings.openai_api_key,
            },
        },
        "retriever_config": {"type": "simple", "params": {}},
        "service_config": {
            "system_prompt": "You are a helpful Assisatant",
            "query_wrapper_prompt": "",
            "chunk_size": 1000,
            "chunk_overlap": 100,
            "context_window": 128000,
        },
        "base_config": {"params": {"similarity_top_k": top_k, "memory_window": 128000}},
    }

    url = f"{RAG_API_URL}rag/configurations/configure/"

    payload = json.dumps(configuration)
    headers = {"accept": "application/json", "Content-Type": "application/json"}

    response = requests.request("POST", url, headers=headers, data=payload)

    print(response.json())

    return response.json()["rag_id"]

class RagStoreService:
    def __init__(self, rag_store_manager: RagStoreManager):
        self.rag_store_manager = rag_store_manager

    def create_rag_store(
        self, project_id: str, collection: any, rag_store: dict, top_k: int = 10
    ) -> str:
        rag_id = create_and_configure_rag(index_name=project_id, top_k=top_k)
        self.rag_store_manager.create_rag_store(collection, rag_id, rag_store)
        return rag_id

    def update_rag_store(self, rag_store_id: str, rag: dict):
        self.rag_store_manager.update_rag_store(
            settings.db[settings.rag_stores_collection_name], rag_store_id, rag
        )

    def get_rag_store(self, rag_store_id: str):
        return self.rag_store_manager.get_rag_store(
            settings.db[settings.rag_stores_collection_name], rag_store_id
        )
