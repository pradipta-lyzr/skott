import requests

def post_to_medium_(token: str, title: str, content: str, publish_status="draft"):
    
    headers = {
        "Accept":	"text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Encoding"	:"gzip, deflate, br",
        "Accept-Language"	:"en-US,en;q=0.5",
        "Connection"	:"keep-alive",
        "Host"	:"api.medium.com",
        "Authorization": "Bearer {}".format(token),
        "Upgrade-Insecure-Requests":	"1",
        "User-Agent":	"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:89.0) Gecko/20100101 Firefox/89.0"
    }
    
    response = requests.get("https://api.medium.com/v1/me", headers=headers)
    if response.status_code == 200:
        user_id = response.json()["data"]["id"]
    else:
        print(f"Failed to retrieve user ID: {response.status_code} - {response.text}")
        return None

    data = {
        "title": title,
        "contentFormat": "markdown",
        "content": content,
        "tags": [],
        "publishStatus": publish_status,
    }
    
    url = f"https://api.medium.com/v1/users/{user_id}/posts"
    response = requests.post(url, headers=headers, json=data)
    if response.status_code in [200, 201]:
        response_json = response.json()
        pub_url = response_json["data"]["url"]
        return {"blog_url": pub_url}
    else:
        print(f"Failed to post article: {response.status_code} - {response.text}")
        return None
