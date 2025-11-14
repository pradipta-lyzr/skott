import json

import boto3


class SQSManager:
    def __init__(self, queue_url, aws_access_key, aws_secret_key, region_name):
        self.queue_url = queue_url
        self.sqs_client = boto3.client(
            "sqs",
            aws_access_key_id=aws_access_key,
            aws_secret_access_key=aws_secret_key,
            region_name=region_name,
        )

    def send_message(self, message_body):
        response = self.sqs_client.send_message(
            QueueUrl=self.queue_url, MessageBody=json.dumps(message_body)
        )
        return response
