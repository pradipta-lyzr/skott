import os

from pymongo import MongoClient

from utils.settings import Settings


# from dotenv import load_dotenv


# load_dotenv("/Users/khushpatel2002/lyzr/skott-users-backend/.env")


settings = Settings(
    env=os.getenv("SKOTT_ENV", "dev"),
    sqs_queue_url=os.getenv("SKOTT_QUEUE_URL"),
    tools_api_url=os.getenv("TOOLS_API_URL"),
    aws_access_key=os.getenv("AWS_ACCESS_KEY"),
    aws_secret_key=os.getenv("AWS_SECRET_KEY"),
    region_name="us-east-1",
    mongo_db_client=MongoClient(os.getenv("MONGO_DB_URL")),
    s3_bucket_name=os.getenv("AWS_BUCKET_NAME"),
    qdrant_db_host=os.getenv("QDRANT_DB_HOST"),
    qdrant_db_port=os.getenv("QDRANT_PORT"),
    lyzr_search_url=os.getenv("LYZR_SEARCH_URL"),
    agent_factory_url=os.getenv("AGENT_FACTORY_URL"),
    unsplash_access_key=os.getenv("UNSPLASH_ACCESS_KEY"),
    search_engine_id=os.getenv("SEARCH_ENGINE_ID"),
    custom_search_api_key=os.getenv("GOOGLE_CUSTOM_SEARCH_API_KEY"),
    openai_api_key=os.getenv("OPEN_AI_KEY")
)


print(settings)

settings.db = settings.mongo_db_client[settings.db_name]
settings.agent_db = settings.mongo_db_client["agent"]
