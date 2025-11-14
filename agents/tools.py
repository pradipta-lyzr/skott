from utils import settings

perplexity_openapi_config = {
    "openapi": {
        "openapi": "3.1.0",
        "info": {
            "title": "Perplexity Query API",
            "description": "API to get perplexity data based on a query.",
            "version": "v1.0.0",
        },
        "servers": [{"url": f"{settings.tools_api_url}"}],
        "paths": {
            "/perplexity-search/": {
                "get": {
                    "description": "Searches using the Perplexity AI model and returns the search results.",
                    "operationId": "perplexity_search",
                    "parameters": [
                        {
                            "name": "query",
                            "in": "query",
                            "description": "The search query to be processed",
                            "required": True,
                            "schema": {"type": "string"},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Successful response",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "perplexity": {
                                                "type": "string",
                                                "description": "The perplexity value for the query",
                                            }
                                        },
                                    }
                                }
                            },
                        }
                    },
                }
            }
        },
    }
}
