import os
import re
import uuid
from typing import Union
import openai
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from google_search import search, get_useragent

from seo._keyword_extractor import KeywordExtractor

from utils import settings

NUM_ARTICLES = 5 # number of articles to consider while calculating the SERP data

class SEOService:
    def __init__(self, 
                 agent_factory_url="", 
                 seo_agent_id="",
                 keyword_extractor_agent_id="", 
                 chat_with_agent=None):
        self.chat_with_agent = chat_with_agent
        self.seo_agent_id = seo_agent_id
        self.agent_factory_url = agent_factory_url
        self.keyword_extractor = KeywordExtractor(agent_factory_url=agent_factory_url, agent_id=keyword_extractor_agent_id, verbose=True, chat_with_agent=chat_with_agent)
        self._current_serp_info = None


    async def get_guidelines(self, topic: str, context: str) -> str:
        intent_prompt = """Your are a professional SEO expert. Your will be given a topic and other instructions. 
Your task is to understand which of the following type should the article be from the given information:
1. TOFU: A generic article, broadly covering the topic targetting top of the funnel audience.
2. MOFU: A more detailed and more informative article about the topic targetting middle of the funnel audience.
3. BOFU: A even more detailed article, about a specific niche for bottom of the funnel article.

Then you need to understand the search intent of the topic based on the instructions that the user wants to target. Categorise based on the following intents:
1. Commercial
2. Navigational
3. Transactional
4. Informational

Return your response in the exact following format with the comma included:
<FUNNEL>Your-chosen-funnel-here</FUNNEL>,<INTENT>Your-chosen-intent-here</INTENT>

Topic Given By User: {TOPIC}

Instructions Given By User: 
<Instructions>
{CONTEXT}
</Instructions>
"""
        intent_response = self.chat_with_agent(
            self.agent_factory_url,
            "default_user",
            self.seo_agent_id,
            str(uuid.uuid4()),
            intent_prompt.format(TOPIC=topic, CONTEXT=context),
        )
        funnel = ""
        intent = ""
        if intent_response:
            pattern = r"<FUNNEL>(.*?)<\/FUNNEL>.*<INTENT>(.*?)<\/INTENT>"
            matches = re.search(
                pattern,
                intent_response.get("response", ""),
            )
            funnel = matches.group(1)
            intent = matches.group(2)

        guidelines_prompt = """You are an Expert SEO Content Strategist. Your task is to create detailed GUIDELINES PROMPT for writing and formatting a TOFU, MOFU or BOFU article that aligns with the required search intent. You MUST follow these step-by-step instructions to generate the guidelines:

1. ANALYZE the top 10 articles from Google to understand current trends and successful strategies. Pay attention to their FORMAT and STRUCTURE and Decide What format to use and mention that in the guidelines. Choose one of HOW-TO articles, LIST-STYLE articles, OPINION editorials, COMPARISON studies, or STEP-BY-STEP tutorials for the current article based on what is being used the most in top 10 articles.
  
2. DETERMINE the content ANGLE used in the top articles. Take note of any UNIQUE PERSPECTIVES or themes that stand out and mention them in the guidelines. 

3. Mention the category(TOFU, MOFU, BOFU) and the search intent in the guidelines.

4. Clearly Lay out the user instructions as a clear and concise steps and emphasize on the user requirements throughout the guidelines:
<User Instructions>
I want to wrtite about the topic: {TOPIC}.
It should be a {CATEGORY} article.
The search intent is: {INTENT}.
{INSTRUCTIONS}
</User Instrions>

Make sure to present your guidelines in a clear and concise way that covers all the aspects mentioned above.

<GOOGLE_ARTICLES>
{ARTICLES}
</GOOGLE_ARTICLES>

Example Guideline:
You need to write a MOFU article with informational intent. The format of the article should be a List type article. The content angle should be to consider performance related issues for AI agents. The user wants you to focus on this key areas:
1. Example requirements
2. Example...
""" 
        if funnel and intent:
            articles = ""
            serp_data = await search(topic)

            organic_results = serp_data.get("organic_links", [])
            for result in organic_results:
                articles += f"""Title: {result.title}\nUrl: {result.url}\n\n"""
            guidelines_response = self.chat_with_agent(
                self.agent_factory_url,
                "default_user",
                self.seo_agent_id,
                str(uuid.uuid4()),
                guidelines_prompt.format(TOPIC=topic, CATEGORY=funnel, INTENT=intent, ARTICLES=articles, INSTRUCTIONS=context),
            )
            guidelines = ""
            if guidelines_response:
                guidelines = guidelines_response.get("response", "")

            return guidelines
        return ""


    # get keywords from an article
    def _get_keywords(self, text: str, guidelines: str) -> list[list[str]]:
        return self.keyword_extractor.extract_keywords(text, guidelines)

    # get information from a markdown article
    def _process_markdown_content(self, content: str, guidelines: str) -> dict:
        headers = set()
        paragraphs = set()
        words = set()
        keywords = []
        length = 0
        images = 0
        for line in content.splitlines():
            # ignore empty lines
            if line == "":
                continue
            if line.startswith("#"):
                length += len(line)
                headers.add(line)
            elif line.startswith("!["):
                images += 1
            elif len(line) > 250:
                length += len(line)
                paragraphs.add(line)
            else:
                continue

            # add words
            for word in line.split(" "):
                if word != "":
                    words.add(word)

        # get initial keywords
        keywords = self._get_keywords(content, guidelines)[0]
        return {"headers": headers, "paragraphs": paragraphs, "words": words, "keywords": keywords,
                "content_length": length, "images": images}

    # fetch url data -> convert to markdown -> process it for info
    async def _scrape_article(self, url: str, guidelines: str) -> dict[str, Union[int, list[str]]]:
        try:
            response = requests.get(url,  headers={
                "User-Agent": get_useragent()
            }, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
    
            # Get article title
            title = soup.title.string if soup.title else "No title found"
    
            # Get all the textual content
            text = str(soup)
            text = md(text, heading_style="ATX", strip=["\n"])
            return self._process_markdown_content(text, guidelines)
        except Exception as e:
            print("Can not scrape article, Reason:", e)
            return None

    @staticmethod
    def _score(ideal: int, received: int, total_score: int, max_diff: int =500) -> int:
        diff = abs(ideal - received)

        if diff >= max_diff:
            return 0

        score = total_score - (diff / max_diff) * total_score

        return int(round(max(score, 0), 2))

    # get from data about front page articles about a topic
    async def process_topic(self, topic: str, guidelines: str):
        try:
            # search for a topic using google search api
            results = await search(topic)
    
            print(results)
            organic_results = results.get("organic_links", [])
    
            # store site information to draw insights from
            serp_data = {"pages": {}}
            # fetch top 3 SERP competitors
            for result in list(organic_results)[:NUM_ARTICLES]:
                print(result)
                data = await self._scrape_article(result.url, guidelines)
                serp_data["pages"][result] = data
            self._current_serp_info = serp_data
            return self._current_serp_info
        except Exception as e:
            print("Can not process topic, reason:", e)
            return None

    # scores the blog based on it's structure from front page articles about the topic
    def get_seo_score(self, blog: str) -> int:
        ideal = self.get_ideal_values()

        # average content length
        content_length = ideal["content_length"]
        # average number of headers, paragraphs, words, images
        words = ideal["words"]
        paragraphs = ideal["paragraphs"]
        images = ideal["images"]
        headers = ideal["headers"]
        keywords = set()

        for _, v in self._current_serp_info["pages"].items():
            keywords.update(v["keywords"])

        structure_score = 0 # max can be 60
        metrics = self._process_markdown_content(blog, "Pick all the keywords you can find in the article")

        # check if our content length matches the average content length
        structure_score += self._score(content_length, metrics["content_length"], 10, max_diff=content_length // 2)
        # check if our word count matches the average word count
        structure_score += self._score(words, len(metrics["words"]), 10, max_diff=words // 2)
        # check if our paragraphs count matches the average paragraphs count
        structure_score += self._score(paragraphs, len(metrics["paragraphs"]), 10, max_diff=paragraphs // 2)
        # check if our headers count matches the average headers count
        structure_score += self._score(headers, len(metrics["headers"]), 10, max_diff=headers // 2)
        # check if our images count matches the average images count
        structure_score += self._score(images, metrics["images"], 10, max_diff=headers // 2)
        blog = blog.lower()
        # see how many keywords are present in the blog
        count = 0
        for word in keywords:
            if word.lower() in blog:
                count += 1
        structure_score += int((count / len(keywords)) * 10)

        return structure_score

    def get_ideal_values(self):
        ideal = {
            "content_length": 15000,
            "words": 2000,
            "paragraphs": 100,
            "headers": 20,
            "images": 10
        }

        number_of_competitors = len(self._current_serp_info["pages"])
        if not self._current_serp_info:
            return ideal

        # Get metrics to compare our blog against
        # for that we need:
        content_length = 0
        headers, paragraphs, words, images = 0, 0, 0, 0
        keywords = set()
        for _, v in self._current_serp_info["pages"].items():
            content_length += v["content_length"]
            headers += len(v["headers"])
            paragraphs += len(v["paragraphs"])
            words += len(v["words"])
            images += v["images"]
            keywords.update(v["keywords"])

        # average content length
        content_length /= number_of_competitors
        # average number of headers, paragraphs, words, images
        words /= number_of_competitors
        paragraphs /= number_of_competitors
        images /= number_of_competitors
        headers /= number_of_competitors
        ideal["content_length"] = content_length
        ideal["words"] = words
        ideal["paragraphs"] = paragraphs
        ideal["headers"] =  headers
        ideal["images"] = images
        return ideal

    def get_serp_data(self) -> Union[dict, None]:
        return self._current_serp_info
