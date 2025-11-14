import argparse
import asyncio
import json

from posts.endpoints import generate_post_endpoint
from posts.endpoints import post_blogs

async def main():
    parser = argparse.ArgumentParser()

    parser.add_argument('-j', '--json', type=str, help='JSON string containing the input data')

    args = parser.parse_args()
     
    data = {}

    if args.json:
        try:
            formatted_json = args.json.replace("'", '"')
            data = json.loads(formatted_json)
        except json.JSONDecodeError as e:
            print(f"Invalid JSON: {e}")
            return

    action = data.get('action')

    if action == "publish_blogs":
        project_id = data.get('project_id')
        response = await post_blogs(project_id=project_id)
        print(f'Blog published for project_id {project_id} {response}')

    elif action == "create_post":
        project_id = data.get('project_id')
        topic_id = data.get('topic_id', 'No topic_id provided')
        await generate_post_endpoint(project_id=project_id, topic_id=topic_id)
        print(f'Blog created for project_id {project_id} of topic_id "{topic_id}" ')


if __name__ == '__main__':
    asyncio.run(main())
