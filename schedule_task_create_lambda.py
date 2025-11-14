import json
import logging
import os
import datetime
import boto3
import requests
from pymongo import MongoClient



logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


MONGO_URI = os.getenv("MONGO_URI")
SKOTT_BACKEND_URL = os.getenv("SKOTT_BACKEND_URL")
SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL")
AWS_REGION = os.getenv("AWS_REGION")

if not MONGO_URI or not SKOTT_BACKEND_URL or not SQS_QUEUE_URL or not AWS_REGION:
    raise EnvironmentError(
        "MONGO_URI, SKOTT_BACKEND_URL, SQS_QUEUE_URL, and AWS_REGION environment variables must be set"
    )


class SchedulerManager:
    def __init__(self, mongo_db):
        self.scheduler_collection = mongo_db["worker"]

    def save_state(self, project_id, index, session_log, execution_date):
        try:
            self.scheduler_collection.update_one(
                {"project_id": project_id, "name": "round_robin_index"},
                {
                    "$set": {
                        "index": index,
                        "last_execution_date": execution_date.isoformat(),
                    },
                    "$push": {"session_logs": session_log},
                },
                upsert=True,
            )
            
            logger.info(f"State saved for project {project_id} with index {index}.")
        except Exception as e:
            logger.error(f"Error saving state for project {project_id}: {e}")

    def load_state(self, project_id):
        try:
            config = self.scheduler_collection.find_one(
                {"project_id": project_id, "name": "round_robin_index"}
            )
            if config:
                last_execution_date = config.get("last_execution_date")
                if last_execution_date:
                    last_execution_date = datetime.datetime.fromisoformat(
                        last_execution_date
                    ).date()
                logger.debug(
                    f"Loaded state for project {project_id}. Index: {config.get('index')}, Last Execution Date: {last_execution_date}"
                )
                return config.get("index", 0), last_execution_date
            logger.debug(f"No state found for project {project_id}.")
            return 0, None
        except Exception as e:
            logger.error(f"Error loading state for project {project_id}: {e}")
            return 0, None


class ProjectProcessor:
    def __init__(self, scheduler_manager, skott_backend_url, headers, sqs_client, sqs_queue_url):
        self.scheduler_manager = scheduler_manager
        self.skott_backend_url = skott_backend_url.rstrip("/")
        self.headers = headers
        self.sqs_client = sqs_client
        self.sqs_queue_url = sqs_queue_url

    def get_orgs(self):
        try:
            url = f"{self.skott_backend_url}/v1/projects/all"
            response = requests.get(url, headers=self.headers, timeout=1200)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching organizations: {e}")
            return None

    def get_projects_by_org(self, org):
        try:
            url = f"{self.skott_backend_url}/v1/projects/org/{org}"
            response = requests.get(url, headers=self.headers, timeout=1200)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching projects for organization {org}: {e}")
            return None

    def get_project(self, project_id):
        try:
            url = f"{self.skott_backend_url}/v1/projects/{project_id}"
            response = requests.get(url, headers=self.headers, timeout=1200)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching project {project_id}: {e}")
            return None

    def get_project_topics(self, project_id):
        try:
            url = f"{self.skott_backend_url}/v1/projects/{project_id}/topics?page=1&limit=1000"
            response = requests.get(url, headers=self.headers, timeout=1200)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching topics for project {project_id}: {e}")
            return None

    def publish_to_sqs(self, message_body):
        try:
            json_message_body = json.dumps(message_body)

            print(f"Message to be sent to SQS: {json_message_body}")
    
            response = self.sqs_client.send_message(
                QueueUrl=self.sqs_queue_url, MessageBody=json_message_body
            )
            logger.info(f"Message sent to SQS. MessageId: {response.get('MessageId')}")
        except Exception as e:
            logger.error(f"Failed to send message to SQS: {e}")

    def create_posts(self, project):
        try:
            project_id = project["project_id"]
            topics = [topic for topic in project["topics"] if topic["enabled"]]
            post_limit = project.get("post_limit", 0)

            if not topics or post_limit == 0:
                logger.warning(
                    f"No enabled topics or post limit set for project {project_id}."
                )
                return

            num_topics = len(topics)
            current_index, last_execution_date = self.scheduler_manager.load_state(
                project_id
            )

            today = datetime.datetime.now().date()
            if last_execution_date == today:
                logger.info(f"Project {project_id} has already been processed today.")
                return

            topics_to_send_count = min(post_limit, num_topics)
            topics_to_send = []
            for _ in range(topics_to_send_count):
                topics_to_send.append(topics[current_index])
                current_index = (current_index + 1) % num_topics

            for topic in topics_to_send:
                for _ in range(post_limit):
                    message_body = {
                        "action": "create_post",
                        "project_id": project_id,
                        "topic_id": topic["topic_id"],
                    }
                    print(message_body)
                    self.publish_to_sqs(message_body)

            session_log = {
                "timestamp": datetime.datetime.now(),
                "topics": topics_to_send,
            }

            self.scheduler_manager.save_state(
                project_id, current_index, session_log, today
            )
        except Exception as e:
            logger.error(
                f"Error creating posts for project {project['project_id']}: {e}"
            )

    def post_blogs(self, project):
        try:
            project_id = project["project_id"]
            logger.info(f"Preparing to publish blogs for project {project_id}.")
            message_body = {"action": "publish_blogs", "project_id": project_id}
            print(message_body)
            self.publish_to_sqs(message_body)
            logger.info(
                f"Successfully queued blog publication for project {project_id}."
            )
        except Exception as e:
            logger.error(f"Error in post_blogs for project {project_id}: {e}")
            raise


class Worker:
    def __init__(self, project_processor):
        self.project_processor = project_processor

    def run(self):
        try:
            logger.info("Starting worker run.")
            orgs = self.project_processor.get_orgs()
            if orgs:
                for org in orgs.get("projects", []):
                    org_id = org["org"]
                    logger.info(f"Processing organization {org_id}.")
                    projects_response = self.project_processor.get_projects_by_org(
                        org_id
                    )
                    if projects_response:
                        projects = projects_response.get("projects", [])
                        for project in projects:
                            if project.get("activate"):
                                logger.info(
                                    f"Processing project {project['project_id']} for organization {org_id}."
                                )
                                self.project_processor.create_posts(project)
                                # self.project_processor.post_blogs(project)
                            else:
                                logger.warning(
                                    f"Project status inactive {project['project_id']}"
                                )
                    logger.info(f"Finished processing organization {org_id}.")
            logger.info("Finished worker run.")
        except Exception as e:
            logger.error(f"Error during worker run: {e}")



def handler(event, context):
    print("Current Ttime: ",datetime.datetime.now())
    client = MongoClient(MONGO_URI)
    db = client["skott_agentic_dev"]

    sqs_client = boto3.client("sqs")

    scheduler_manager = SchedulerManager(db)
    project_processor = ProjectProcessor(
        scheduler_manager,
        skott_backend_url=SKOTT_BACKEND_URL,
        headers={"accept": "application/json"},
        sqs_client=sqs_client,
        sqs_queue_url=SQS_QUEUE_URL,
    )
    worker = Worker(project_processor)
    worker.run()
    return {
        'statusCode': 200,
        'body': json.dumps('Hello from Lambda!')
    }
