from dataclasses import dataclass
from pymongo import MongoClient


@dataclass
class Settings:
    """
    Settings class for the application
    """

    mongo_db_client: MongoClient
    sqs_queue_url: str
    tools_api_url: str
    aws_access_key: str
    aws_secret_key: str
    region_name: str
    s3_bucket_name: str
    qdrant_db_host: str
    qdrant_db_port: str
    lyzr_search_url:str
    agent_factory_url: str
    unsplash_access_key:str
    env: str = "dev"
    db: any = None
    agent_db: any = None
    # collections
    agents_collection_name: str = "agents"
    posts_collection_name: str = "posts"
    projects_collection_name: str = "projects"
    data_stores_collection_name: str = "data_stores"
    rag_stores_collection_name: str = "rag_stores"
    image_stores_collection_name: str = "image_stores"
    integrations_collection_name: str = "integrations"
    schema_version: str = 3
    openai_api_key: str = ""
    # for google search (SEOService)
    search_engine_id: str = ""
    custom_search_api_key: str = ""
    

    def __post_init__(self):
        if self.env == "prod":
            self.db_name = "skott_agentic_prod"
        elif self.env == "dev":
            self.db_name = "skott_agentic_dev"
