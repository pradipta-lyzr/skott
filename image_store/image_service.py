import uuid
import sys
import requests
import base64
from utils import settings
from openai import OpenAI
from io import BytesIO

class ImageService:
    def __init__(self):
        self._access_key = settings.unsplash_access_key

    def search_photos(self, provider, query, per_page=20, page=1):
        if provider == "unsplash":
            return self._search_unsplash(query, per_page, page)
        else:
            raise ValueError(f"Unsupported provider '{provider}'.")

    def generate_and_store_photo(self, provider, prompt, image_store_service=None):
        if provider == "dall-e":
            if not image_store_service:
                raise Exception("Image store service is required to store generated images.")
            b64_string = self._generate_dalle_image(prompt)
            image_data = base64.b64decode(b64_string)
            image_file = BytesIO(image_data)
            image_url = image_store_service.upload_image_to_s3(image_file, f"{str(uuid.uuid4())}.png")
            return image_url
        else:
            raise ValueError(f"Unsupported provider '{provider}'.")

    def _generate_dalle_image(self, prompt):
        try:
            client = OpenAI(api_key=settings.openai_api_key)
            response = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1024x1024",
                quality="standard",
                response_format="b64_json",
                n=1,
            )
            if not response:
                raise Exception("Can not generate image, something went wrong.")
            return response.data[0].b64_json
        except Exception as e:
            print("Something went wrong, reason: ", e)
            sys.exit(1)


    def _search_unsplash(self, query, per_page, page):
        base_url = "https://api.unsplash.com"
        headers = {
            "Accept-Version": "v1",
            "Authorization": f"Client-ID {self._access_key}",
        }
        url = f"{base_url}/search/photos"
        params = {"query": query, "per_page": per_page, "page": page}

        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            image_urls = [result["urls"]["regular"] for result in data["results"]]
            return image_urls
        except requests.exceptions.HTTPError as http_err:
            print(f"Unsplash HTTP error occurred: {http_err}")
            print(f"Response: {response.text}")
            sys.exit(1)
        except requests.exceptions.RequestException as err:
            print(f"Unsplash Error occurred: {err}")
            sys.exit(1)
        except ValueError as json_err:
            print(f"Unsplash JSON decode error: {json_err}")
            sys.exit(1)
