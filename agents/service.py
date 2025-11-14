from datetime import datetime
import json
import os
import re
import uuid
from typing import List

import requests

from agents.prompts import (
    CONTENT_FORMATTER,
    QUESTION_GENERATOR,
    REGENERATION_PROMPT,
    SECTIONAL_QUESTION_GENERATOR,
    RELATED_TOPIC_GENERATOR,
    OUTLINE_GENERATOR,
    OUTLINE_REFINER,
    EXPERT_PERSONA_GENERATOR,
    ANSWER_GENERATOR,
    SECTION_WRITTER,
    SECTION_IMAGE_NECESSITY_EVALUATION,
    SECTION_RAG_IMAGE_SELECTION,
    KEYWORD_EXTRACTOR_PROMPT,
    SEO_EXPERT_PROMPT,
)
from agents.tools import perplexity_openapi_config
from rag_store.service import (
    parse_text,
    retrieve,
    train_rag_system,
)
from image_store import image_service, image_store_service
from utils import settings

from seo.service import  SEOService

FEATURES = [
    {"type": "SHORT_TERM_MEMORY", "config": {}, "priority": 0},
    {"type": "LOGGING", "config": {}, "priority": 0},
]


def lyzr_search(query: str):
    url = f"{settings.lyzr_search_url}search"

    payload = json.dumps(
        {
            "query": query,
            "history": [{"content": "", "role": "user"}],
            "model": "gpt-3.5-turbo",
            "n_results": 6,
        }
    )
    headers = {"accept": "application/json", "Content-Type": "application/json"}

    response = requests.request("POST", url, headers=headers, data=payload)

    return response.json()


def get_agent(base_url, agent_id):
    url = f"{base_url}v1/agent/{agent_id}"
    payload = {}
    headers = {"accept": "application/json"}

    try:
        response = requests.request(
            "GET", url, headers=headers, data=payload, timeout=900
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        return None
    except Exception as err:
        print(f"Other error occurred: {err}")
        return None


def create_environment(base_url, features, tools, llm_api_key):
    url = f"{base_url}v1/environment/"
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
    }
    data = {"features": features, "tools": tools, "llm_api_key": llm_api_key}

    try:
        response = requests.post(url, headers=headers, json=data, timeout=900)
        response.raise_for_status()
        print("Environment created successfully.")
        return response.json()["env_id"]
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        return None
    except Exception as err:
        print(f"Other error occurred: {err}")
        return None


def create_agent(
    base_url,
    env_id,
    system_prompt,
    name,
):
    url = f"{base_url}v1/agent/"
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
    }
    data = {
        "env_id": env_id,
        "system_prompt": system_prompt,
        "name": name,
        "agent_persona": "",
        "agent_instructions": "",
        "agent_description": "",
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=900)
        response.raise_for_status()
        print("Agent created successfully.")
        return response.json()["agent_id"]
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        return None
    except Exception as err:
        print(f"Other error occurred: {err}")
        return None


def update_agent(base_url, agent_id, data):
    
    url = f"{base_url}v1/agent/{agent_id}"
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
    }
    payload = json.dumps(data)
    try:
        response = requests.request("PUT", url, headers=headers, data=payload)
        response.raise_for_status()
        print("Agent created successfully.")
        return response.json()["agent_id"]
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        return None
    except Exception as err:
        print(f"Other error occurred: {err}")
        return None


def create_tools(base_url, openapi_config):
    url = f"{base_url}v1/create_tools"
    headers = {"accept": "application/json", "Content-Type": "application/json"}
    payload = json.dumps(perplexity_openapi_config)

    try:
        response = requests.request(
            "POST", url, headers=headers, data=payload, timeout=900
        )
        response.raise_for_status()
        print("Tools created successfully.")
        return response.json()["tool_ids"]
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        return None
    except Exception as err:
        print(f"Other error occurred: {err}")
        return None


def chat_with_agent(base_url, user_id, agent_id, session_id, message):
    url = f"{base_url}v1/chat/"
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
    }
    data = {
        "user_id": user_id,
        "agent_id": agent_id,
        "session_id": session_id,
        "message": message,
    }
    try:
        response = requests.post(url, headers=headers, json=data, timeout=900)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        return None
    except Exception as err:
        print(f"Other error occurred: {err}")
        return None


class AgentService:
    def __init__(self):
        self.agent_factory_url = settings.agent_factory_url
        self.agent_names = [
            "related_topic_generator_agent",
            "expert_persona_generator_agent",
            "question_generator_agent",
            "answer_generator_agent",
            "outline_generator_agent",
            "outline_refiner_agent",
            "section_writter_agent",
            "sectional_question_generator_agent",
            "content_formatter_agent",
            "section_image_necessity_evaluation_agent",
            "section_rag_image_selection_agent",
            "keyword_extractor_agent",
            "seo_expert_agent",
        ]
        
        self.agent_configurations = {
            "related_topic_generator_agent": {"prompt": RELATED_TOPIC_GENERATOR, "features": FEATURES},
            "expert_persona_generator_agent": {"prompt": EXPERT_PERSONA_GENERATOR, "features": FEATURES},
            "question_generator_agent": {"prompt": QUESTION_GENERATOR, "features": FEATURES},
            "answer_generator_agent": {"prompt": ANSWER_GENERATOR, "features": FEATURES},
            "outline_generator_agent": {"prompt": OUTLINE_GENERATOR, "features": FEATURES},
            "outline_refiner_agent": {"prompt": OUTLINE_REFINER, "features": FEATURES},
            "section_writter_agent": {"prompt": SECTION_WRITTER, "features": FEATURES},
            "sectional_question_generator_agent": {"prompt": SECTIONAL_QUESTION_GENERATOR, "features": FEATURES},
            "content_formatter_agent": {"prompt": CONTENT_FORMATTER, "features": FEATURES},
            "section_image_necessity_evaluation_agent": {"prompt": SECTION_IMAGE_NECESSITY_EVALUATION, "features": FEATURES},
            "section_rag_image_selection_agent": {"prompt": SECTION_RAG_IMAGE_SELECTION, "features": FEATURES},
            "keyword_extractor_agent": {"prompt": KEYWORD_EXTRACTOR_PROMPT, "features": []},
            "seo_expert_agent": {"prompt": SEO_EXPERT_PROMPT, "features": []},
        }

    def create_regeneration_agent(self):
        features = [
            {"type": "SHORT_TERM_MEMORY", "config": {}, "priority": 0},
            {"type": "LOGGING", "config": {}, "priority": 0},
        ]

        env_id = create_environment(
            self.agent_factory_url,
            features=features,
            tools=[],
            llm_api_key=settings.openai_api_key,
        )

        agent_id = create_agent(
            base_url=self.agent_factory_url,
            env_id=env_id,
            system_prompt=REGENERATION_PROMPT,
            name="skott regeneration agent",
        )

        return {"regeneration_agent_id": agent_id}
    
    def create_base_agent(
        self, name: str, prompt: str, features: any, tools: List = []
    ):

        env_id = create_environment(
            self.agent_factory_url,
            features=features,
            tools=tools,
            llm_api_key=settings.openai_api_key,
        )

        agent_id = create_agent(
            base_url=self.agent_factory_url,
            env_id=env_id,
            system_prompt=prompt,
            name=name,
        )

        return {name: agent_id}
    def get_agent(self, agent_id):
        return get_agent(base_url=self.agent_factory_url, agent_id=agent_id)

    def update_agent(self, agent_id, data):
        return update_agent(
            base_url=self.agent_factory_url, agent_id=agent_id, data=data
        )

    def create_storm_agents(self):
        agents = {}
        for agent_name, config in self.agent_configurations.items():
            created_agent = self.create_base_agent(agent_name, **config)
            agents.update(created_agent)
        regeneration_agent = self.create_regeneration_agent()
        agents.update(regeneration_agent)
        return agents

    def create_missing_agents(self, missing_agents):
        return {agent: self.create_base_agent(agent, **self.agent_configurations[agent])[agent] for agent in missing_agents}


    async def update_project_agents(self,project_id: str,project_service): 
        project = project_service.get_project(project_id=project_id)
        missing_agents = [agent for agent in self.agent_names if agent not in project or not project[agent]]
        print(missing_agents)
        if missing_agents:
            new_agents = self.create_missing_agents(missing_agents)
            project_service.project_manager.add_data(new_agents)
        
        for agent_name, agent_id in project.items():
            if agent_name in self.agent_names and agent_id:
                config = self.agent_configurations.get(agent_name, {})
                print(config)
                if config:
                    update_data = {"system_prompt": config["prompt"], "features": config["features"]}
                    self.update_agent(agent_id, update_data)

        
    async def create_blog_draft(
        self, project_id: str, project_service, topic_json, scratchpad_id, post_service
    ):
        topic = topic_json["text"]
        internet_search = topic_json["internet_search"]

        project = project_service.get_project(project_id=project_id)
        proj_rag_store_id = project["rag_store"]
        post_context = topic_json["context"]
        seo = SEOService(
            agent_factory_url=self.agent_factory_url, 
            keyword_extractor_agent_id=project["keyword_extractor_agent"], 
            seo_agent_id=project["seo_expert_agent"], 
            chat_with_agent=chat_with_agent,
        )
        post_context = ""
        seo_keywords = set()
        try:
            post_context = await seo.get_guidelines(topic, post_context)
            print("GUIDELINES", post_context)
            serp_data = await seo.process_topic(topic, post_context)
            if serp_data:
                for _, page in serp_data["pages"].items():
                    if page:
                        seo_keywords.update(page["keywords"])
        except Exception as e:
            print("Something went wrong with SEO phase, Reason:", e)

        print("SEO KEYWORDS", seo_keywords)
        user_prompt = (
            """The main topic for the blog post is:\n\n<topic>\n{TOPIC}\n</topic>,
            Use the following user given instructions to create the related topics:
            <INSTRUCTIONS>
            {CONTEXT}
            </INSTRUCTIONS>
            The following keywords are crucial for SEO and you must create related topics such that most of these keywords can be used while writing about the topic: <seo_keywords>{SEO_KEYWORDS}</seo_keywords>"""
        )
        related_topics_response = chat_with_agent(
            self.agent_factory_url,
            "default_user",
            project["related_topic_generator_agent"],
            str(uuid.uuid4()),
            user_prompt.format(TOPIC=topic, CONTEXT=post_context, SEO_KEYWORDS=seo_keywords),
        )
        if related_topics_response:
            pattern = re.compile(r"<sub_topics>([\s\S]*?)<\/sub_topics>", re.DOTALL)
            related_topics = (
                pattern.search(related_topics_response.get("response", ""))
                .group(1)
                .strip()
            )
        print("RELATED_TOPICS-----", related_topics)
        user_prompt = """The blog topic is:\n\n<topic>\n{TOPIC}\n</topic>\n\n<related_topics>\n{RELATED_TOPICS}\n<related_topics>"""
        perspectives_response = chat_with_agent(
            self.agent_factory_url,
            "default_user",
            project["expert_persona_generator_agent"],
            str(uuid.uuid4()),
            user_prompt.format(TOPIC=topic, RELATED_TOPICS=related_topics),
        )
        if perspectives_response:
            pattern = re.compile(
                r"<writer_selection>\s*(.*?)\s*</writer_selection>", re.DOTALL
            )
            content = (
                pattern.search(perspectives_response.get("response", ""))
                .group(1)
                .strip()
            )
            perspectives = re.split(r"\d+\.\s+", content)[1:]

        all_conversations = []
        sources = []
        duplicate_sources = set()
        total_questions = 3
        history = []
        print("PERSPECTIVES-------", perspectives)
        for p in perspectives[:1]:
            history = []
            for i in range(total_questions):

                user_prompt = """Here is the topic you are writing about:
                <topic>
                {TOPIC}
                </topic>

                Your specific focus or perspective for this topic is:
                <perspective>
                {PERSPECTIVE}
                </perspective>

                You are in the middle of a conversation with an expert. Here is the conversation history so far:
                <history>
                {HISTORY}
                </history>

                The user has given the following instructions that you have to follow, Research about what the user wants you to write, Approach the topic from different aspects, avoid asking same questions more than once. Ask questions about the topics to gather as much information as possible from different aspects:
                <INSTRUCTIONS>
                {CONTEXT}
                </INSTRUCTIONS>
                
                The following Keywords are crucial and must be added in your response for SEO, Embed them in your generated questions by creating the questions related to them
                <seo_keywords>
                {SEO_KEYWORDS}
                </seo_keywords>"""

                question_response = chat_with_agent(
                    self.agent_factory_url,
                    "default_user",
                    project["question_generator_agent"],
                    str(uuid.uuid4()),
                    user_prompt.format(TOPIC=topic, PERSPECTIVE=p, HISTORY=history, CONTEXT=post_context, SEO_KEYWORDS=seo_keywords),
                )
                if question_response:
                    question = question_response.get("response", "")

                print(f"QUESTION------", question)
                history.append(question)

                all_context = ""

                if internet_search:
                    print("internet search")
                    web_search_response = lyzr_search(query=question)
                    web_search_results = web_search_response["search_results"]

                    for search_result in web_search_results:
                        if search_result["url"] not in duplicate_sources:
                            all_context += search_result["content"] + "\n"
                            duplicate_sources.add(search_result["url"])
                            sources.append(
                                {
                                    "title": search_result["title"],
                                    "source": search_result["url"],
                                    "content": search_result["content"],
                                }
                            )

                user_data_search_result = await retrieve(
                    rag_id=proj_rag_store_id, query=question
                )

                for user_search_results in user_data_search_result:
                    source = ""
                    if "source" in user_search_results["metadata"]:
                        source = user_search_results["metadata"]["source"]
                    elif "url" in user_search_results["metadata"]:
                        source = user_search_results["metadata"]["url"]
                    all_context += user_search_results["text"] + "\n"
                    sources.append(
                        {
                            "source": source,
                            "content": user_search_results["text"],
                        }
                    )

                user_prompt = """First, carefully read and analyze the following context information:
                <context>
                {CONTEXT}
                </context>

                Now, consider the topic for the blog post:

                <topic>
                {TOPIC}
                </topic>
                                
                The writer has asked the following question related to this topic:

                <question>
                {QUESTION}
                </question>

                The following keywords are crucial for SEO and you must use them while answering the question in a way that makes sense. Try to write about things that use these keywords while also answering the question.
                <seo_keywords>
                {SEO_KEYWORDS}
                </seo_keywords>
                """
                answer_response = chat_with_agent(
                    self.agent_factory_url,
                    "default_user",
                    project["answer_generator_agent"],
                    str(uuid.uuid4()),
                    user_prompt.format(
                        TOPIC=topic, QUESTION=question, CONTEXT=all_context, SEO_KEYWORDS=seo_keywords
                    ),
                )
                if answer_response:
                    answer = answer_response.get("response", "")
                    answer = answer.split("\n\n")

                print("Answer-------", answer)
                history.append(question)
                history.append(answer)

            all_conversations.append(history)
        print("ALL conversations--------", all_conversations)

        text_sources = []
        for i in range(len(sources)):
            doc = {
                "text": sources[i].get("title", " ") + " " + sources[i]["content"],
                "source": sources[i]["source"],
            }
            text_sources.append(doc)
        response = await parse_text(text_sources=text_sources)
        documents = response["documents"]

        await train_rag_system(scratchpad_id, documents)

        blog_posts = post_service.post_manager.get_posts(
            collection=settings.db[f"posts-{project_id}"], page=1, page_size=100
        )
        blog_titles = [
            post.get("blog_title") for post in blog_posts if "blog_title" in post
        ]

        print(f"BLOG TITLES: {blog_titles}")

        user_prompt = (
            """Here's the topic:\n\nTOPIC:{topic}, Blog Title History: {blog_titles}, The following Keywords are crucial for SEO which must to be included in headers in a way that makes sense: {seo_keywords}
            
            The outline should fulfil the user's instructions:
            <User Instructions>
            {user_instructions}
            </User Instructions>"""
        )
        outline_response = chat_with_agent(
            self.agent_factory_url,
            "default_user",
            project["outline_generator_agent"],
            str(uuid.uuid4()),
            user_prompt.format(topic=topic, blog_titles=blog_titles, seo_keywords=seo_keywords, user_instructions=post_context),
        )
        if outline_response:
            outline = outline_response.get("response", "")
        print("DRAFT OUTLINE------", outline)
        user_prompt = """TOPIC:{topic} draft outline: {outline}\n\nlearned information: {conversation}, The following Keywords are crucial for SEO which must to be included: {seo_keywords}

        The outline should fulfil the user's instructions:
        <User Instructions>
        {user_instructions}
        <User Instructions>

        Note:\n\nDo not add "thanks" or "Thanks for reading" or "Thank you for reading this section of our blog post." or any Thanks anywhere in the blog outline. Do not add "Blog title: " or "Title: " in the title of the blog.
        """
        refined_outline_response = chat_with_agent(
            self.agent_factory_url,
            "default_user",
            project["outline_refiner_agent"],
            str(uuid.uuid4()),
            user_prompt.format(
                topic=topic, outline=outline, conversation=all_conversations, seo_keywords=seo_keywords, user_instructions=post_context
            ),
        )
        if refined_outline_response:
            refined_outline = refined_outline_response.get("response", "")
            refined_outline = refined_outline.split("\n\n")
        print("REFINED OUTLINE------", refined_outline)

        used_images = set()
        i = 0

        blog_draft = ""
        user_id = str(uuid.uuid4())
        for section_outline in refined_outline[1::]:
            print("SECTION OUTLINE------", section_outline)
            user_prompt = """Here's the topic:
            
        TOPIC:{topic}
        

        The user has given the following instructions that you have to follow, Research about what the user wants you to write, Approach the topic from different aspects, avoid asking same questions more than once. Ask questions about the topics to gather as much information as possible from different aspects:
        <INSTRUCTIONS>
        {context}
        </INSTRUCTIONS>

        Keywords which are very important for SEO and must be used in the question:
        <seo_keywords>
        {seo_keywords}
        </seo_keywords>
         Question:"""
            sec_question_response = chat_with_agent(
                self.agent_factory_url,
                "default_user",
                project["sectional_question_generator_agent"],
                str(uuid.uuid4()),
                user_prompt.format(topic=section_outline, seo_keywords=seo_keywords, context=post_context),
            )
            if sec_question_response:
                sec_questions = sec_question_response.get("response", "")
                sec_questions = sec_questions.split("\n\n")
            print("SEC QUESTIONS------", sec_questions)
            sources = []
            for q in sec_questions:
                scratchpad_search_result = await retrieve(rag_id=scratchpad_id, query=q)
                sources.extend(scratchpad_search_result)

            user_prompt = """Here is the section outline for the blog section you will be writing:

            <section_outline>
            {SECTION_OUTLINE}
            </section_outline>

            Here are the references you should use to support your writing:

            <references>
            {REFERENCES}
            </references>

            User Instructions:
            <INSTRUCTIONS>
            {CONTEXT}
            </INSTRUCTIONS>
            
            Keywords which are very important for SEO and must be used as keywords embedded within the paragraphs:
            <seo_keywords>
            {SEO_KEYWORDS}
            </seo_keywords>

            Note:\n\nDo not add "thanks" or "Thanks for reading" or "Thank you for reading this section of our blog post." or any Thanks anywhere in the blog section.
            """

            section_response = chat_with_agent(
                self.agent_factory_url,
                "default_user",
                project["section_writter_agent"],
                str(uuid.uuid4()),
                user_prompt.format(
                    SECTION_OUTLINE=section_outline, REFERENCES=json.dumps(sources), CONTEXT=post_context, SEO_KEYWORDS=seo_keywords
                ),
            )
            if section_response:
                section = section_response.get("response", "")
            # ---------------------- BLOG IMAGES ---------------------------------
            
            if (
                project.get("image_library")
                or project.get("external_image_providers")
                or project.get("ai_image_providers")
            ):

                image_selected = False
                selected_rag_image_url = None

                user_prompt = (
                    """The blog section is:\n\n<section>\n{SECTION}\n</section>"""
                )
                image_section_decision_response = chat_with_agent(
                    self.agent_factory_url,
                    "default_user",
                    project["section_image_necessity_evaluation_agent"],
                    user_id + "section_image_necessity_evaluation_agent",
                    user_prompt.format(SECTION=section),
                )
                if image_section_decision_response:

                    decision_pattern = r"<DECISION>(.*?)</DECISION>"
                    decision = re.search(
                        decision_pattern,
                        image_section_decision_response.get("response", ""),
                    ).group(1)

                    if decision == "YES":
                        keywords_pattern = r"<KEYWORDS>(.*?)</KEYWORDS>"
                        prompt_pattern = r"<PROMPT>(.*?)</PROMPT>"

                        keywords = re.search(
                            keywords_pattern,
                            image_section_decision_response.get("response", ""),
                        ).group(1)
                        prompt = re.search(
                            prompt_pattern,
                            image_section_decision_response.get("response", ""),
                        ).group(1)

                        print("Decision:", decision)
                        print("Keywords:", keywords)
                        print("Prompt:", prompt)

                        if project.get("image_library"):
                            image_rag_response = await retrieve(
                                rag_id=project["image_store"], query=prompt
                            )

                            filtered_image_data = [
                                image
                                for image in image_rag_response
                                if image["metadata"]["source"] not in used_images
                            ]
                            if len(filtered_image_data) is not 0:
                                user_prompt = """The blog section is:\n\n<section>\n{SECTION}\n</section> \n\n Here are the Image descriptions {IMAGE_DATA} """
                                rag_image_selection_response = chat_with_agent(
                                    self.agent_factory_url,
                                    "default_user",
                                    project["section_rag_image_selection_agent"],
                                    user_id + "section_rag_image_selection_agent",
                                    user_prompt.format(
                                        SECTION=section,
                                        IMAGE_DATA="\n".join(
                                            [
                                                f'URL: {item["metadata"]["source"]}, Description: {item["text"]}'
                                                for item in filtered_image_data
                                            ]
                                        ),
                                    ),
                                )
                                if rag_image_selection_response:
                                    decision_pattern = r"<DECISION>(.*?)</DECISION>"
                                    decision = re.search(
                                        decision_pattern,
                                        rag_image_selection_response.get(
                                            "response", ""
                                        ),
                                    ).group(1)

                                    if decision == "SELECT":
                                        url_pattern = r"<URL>(.*?)</URL>"
                                        selected_rag_image_url = re.search(
                                            url_pattern,
                                            rag_image_selection_response.get(
                                                "response", ""
                                            ),
                                        ).group(1)
                                        used_images.add(selected_rag_image_url)
                                        image_selected = True
                            if project.get("external_image_providers"):
                                if not image_selected:
                                    image_urls = image_service.search_photos(
                                        "unsplash", keywords
                                    )
                                    selected_rag_image_url = image_urls[i]
                                    image_selected = True
                                    i += 1
                            if project.get("ai_image_providers"):
                                if not image_selected:
                                    image_url = image_service.generate_and_store_photo(
                                        "dall-e", prompt, image_store_service
                                    )
                                    selected_rag_image_url = image_url
                                    image_selected = True
                                    i += 1
                    else:
                        print("Decision:", decision)

                if image_selected:
                    section += f"\n\n![Selected Image]({selected_rag_image_url})\n\n"

            # ---------------------- BLOG IMAGES ---------------------------------
            print("SECTION", section)
            blog_draft += section + "\n\n"
    
        blog_title = remove_markdown(refined_outline[0])

        user_prompt = """Here is the blog you will be working with:
<blog_draft>
{BLOG_DRAFT}
<blog_draft>

Topic of the blog:
<topic>
{TOPIC}
</topic>

User Instructions:
IMPORTANT: KEEP THE ARTICLE FOCUSSED AROUND USERS INSTRUCTIONS IF THERE ARE ANY
<INSTRUCTIONS>
{CONTEXT}
</INSTRUCTIONS>

Keywords which are very important for SEO, Use them naturally where they make sense.:
<seo_keywords>
{SEO_KEYWORDS}
</seo_keywords>

IMPORTANT NOTE: The enhanced blog should be within 1500 words (IMPORTANT), don't change the overall format and outline of the blog, do not remove markdown images from the blog"""
        blog_response = chat_with_agent(
            self.agent_factory_url,
            "default_user",
            project["content_formatter_agent"],
            str(uuid.uuid4()),
            user_prompt.format(BLOG_DRAFT=blog_draft, TOPIC=topic, CONTEXT=post_context, SEO_KEYWORDS=seo_keywords),
        )
        print(blog_response)
        if blog_response:
            blog = blog_response.get("response", "")
            print("BLOG HERE", blog)

        print("BLOG", blog, len(blog))
        

        result = {
            "blog_title": blog_title,
            "blog": [{"content": blog, "created_at": str(datetime.utcnow())}],
            "conversations": all_conversations,
            "sources": sources,
            "perspectives": perspectives,
            "history": history,
        }
        print("DONE")
        return result


def remove_markdown(text):
    text = re.sub(r"^\s*#+\s*", "", text, flags=re.MULTILINE)
    return text.strip()
