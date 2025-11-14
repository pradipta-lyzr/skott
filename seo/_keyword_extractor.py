import time
import uuid
import openai
from tqdm import tqdm
from typing import Mapping, Any, List

class KeywordExtractor:
    def __init__(
        self,
        agent_factory_url = "",
        agent_id = "",
        verbose = False,
        chat_with_agent=None
    ):
        self.agent_factory_url = agent_factory_url
        self.agent_id = agent_id
        self.verbose = verbose
        self.chat_with_agent = chat_with_agent

    def extract_keywords(self, documents: List[str], guidelines: str):
        """Extract topics.

        Arguments:
            documents: The documents to extract keywords from
            candidate_keywords: A list of candidate keywords that the LLM will fine-tune
                        For example, it will create a nicer representation of
                        the candidate keywords, remove redundant keywords, or
                        shorten them depending on the input prompt.

        Returns:
            all_keywords: All keywords for each document
        """
        if isinstance(documents, str):
            if documents:
                documents = [documents]
            else:
                return []
        all_keywords = []
        user_prompt = f"""Below is the given document you have to return the keywords from:
Document:
[DOCUMENT]

Below is the guidelines based on which the user wants to write an article, only choose keywords that make sense in relation to the central theme of the article, Identify the format of the document and if it is not a blog type document, only extract relatable keywords.
<guidelines>
{guidelines}
</guidelines>"""
        for document in tqdm(documents, disable=not self.verbose):
            user_prompt = user_prompt.replace("[DOCUMENT]", document)
            keywords_response = self.chat_with_agent(
                self.agent_factory_url,
                "default_user",
                self.agent_id, 
                str(uuid.uuid4()),
                user_prompt,
            )
            
            keywords = ""
            if keywords_response:
                keywords = keywords_response.get("response", "").strip()

            keywords = [keyword.strip() for keyword in keywords.split(",")]
            all_keywords.append(keywords)
        return all_keywords
