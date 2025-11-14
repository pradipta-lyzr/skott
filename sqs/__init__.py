from sqs.manager import SQSManager
from utils import settings

sqs_queue_url = settings.sqs_queue_url
aws_access_key = settings.aws_access_key
aws_secret_key = settings.aws_secret_key
region_name = settings.region_name

sqs_manager = SQSManager(sqs_queue_url, aws_access_key, aws_secret_key, region_name)
