import os
import json
import requests

SKOTT_BACKEND_API = os.environ.get("SKOTT_BACKEND_API")
print(SKOTT_BACKEND_API)


def generate_post(project_id, post_id):
    url = f"{SKOTT_BACKEND_API}/v1/posts/lambda"
    headers = {
        "accept": "application/json",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    payload = f"project_id={project_id}&post_id={post_id}"
    try:
        response = requests.post(url, headers=headers, data=payload, timeout=900)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"HTTP Request failed: {str(e)}")
        return None


def process_record(record):
    try:
        path_params = record.get("pathParameters", {})
        project_id = path_params.get("project_id", "")
        post_id = path_params.get("post_id", "")

        body = json.loads(record.get("body", "{}"))
        print(body)
        project_id = body.get("project_id", project_id)
        post_id = body.get("post_id", post_id)

        if not project_id:
            print("No project ID found")
            return {"msg": "No project ID found"}

        if not post_id:
            print("No post ID found")
            return {"msg": "No post ID found"}

        if body.get("action_type") == "generate_post":
            response = generate_post(project_id, post_id)
            if response:
                return {"msg": "Post generated successfully", "sent": True}
            else:
                return {"msg": "Error occurred in generating post"}
        else:
            return {"msg": "Invalid action type"}

    except Exception as e:
        print(f"Error processing record: {str(e)}")
        return {"msg": "Internal server error", "error": str(e)}


def lambda_handler(event, context):
    results = []
    records = event.get("Records", [event])

    for record in records:
        result = process_record(record)
        results.append(result)

    return {"statusCode": 200, "body": json.dumps(results)}
