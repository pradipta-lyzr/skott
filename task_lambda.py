import boto3
import os
import json
import logging

# Set up logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

CLUSTER_NAME = os.environ['ECS_CLUSTER_NAME']
TASK_DEFINITION = os.environ['TASK_DEFINITION_NAME']
SUBNETS = os.environ['SUBNETS'].split(',')
SECURITY_GROUPS = os.environ['SECURITY_GROUP'].split(',')

print("ECS_CLUSTER_NAME",CLUSTER_NAME)
print("TASK_DEFINITION",TASK_DEFINITION)
print("TASK_DEFINITION",TASK_DEFINITION)

def create_fargate_task(data: dict):
    ecs_client = boto3.client("ecs")

    cluster_name = CLUSTER_NAME
    launch_type = "FARGATE"
    task_definition = TASK_DEFINITION
    subnets = SUBNETS
    security_groups = SECURITY_GROUPS
    assign_public_ip = "ENABLED"
    network_configuration = {
        "awsvpcConfiguration": {
            "subnets": subnets,
            "securityGroups": security_groups,
            "assignPublicIp": assign_public_ip,
        }
    }

    serialized_data = json.dumps(data)
    overrides = {
        "containerOverrides": [
            {
                "name": "skott-dev",
                "command": [
                    "-j",
                    serialized_data,
                ],
            }
        ]
    }

    # Log the data being sent to Fargate
    logger.info(f"Data being sent to Fargate: {json.dumps(data, indent=2)}")
    logger.info(f"Network Configuration: {json.dumps(network_configuration, indent=2)}")
    logger.info(f"Task Overrides: {json.dumps(overrides, indent=2)}")

    try:
        response = ecs_client.run_task(
            cluster=cluster_name,
            launchType=launch_type,
            taskDefinition=task_definition,
            networkConfiguration=network_configuration,
            overrides=overrides,
            count=1,
        )

        logger.info(f"ECS Task started successfully: {response}")
        return response["ResponseMetadata"]["RequestId"]

    except Exception as e:
        logger.error(f"Failed to start ECS Task: {str(e)}")
        raise

def process_record(record):
    try:
        body = record.get("body")
        if body:
            body = json.loads(body)
        else:
            body = record

        logger.info(f"Processing record with body: {json.dumps(body, indent=2)}")

        response = create_fargate_task(body)

        return {"msg": "Task started successfully", "response": response}

    except Exception as e:
        logger.error(f"Error processing record: {str(e)}")
        return {"msg": "Internal server error", "error": str(e)}

def handler(event, context):
    logger.info("Lambda handler started.")
    results = []
    records = event.get("Records", [event])

    for record in records:
        result = process_record(record)
        results.append(result)

    logger.info(f"Lambda handler completed with results: {json.dumps(results, indent=2)}")
    return {"statusCode": 200, "body": json.dumps(results)}