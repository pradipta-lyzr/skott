import uuid
from io import BytesIO

import PyPDF2
import docx
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter

from data_store.manager import DataStoreManager
from utils import settings


def extract_text_from_pdf(pdf_file):
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page_num in range(len(reader.pages)):
        page = reader.pages[page_num]
        text += page.extract_text()
    return text


def extract_text_from_docx(docx_file):
    docx_file_bytes = BytesIO(docx_file.read())
    doc = docx.Document(docx_file_bytes)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text


def extract_text_from_txt(txt_file):
    text = txt_file.read().decode("utf-8")
    return text


def extract_text_from_youtube(video_id):
    transcript = YouTubeTranscriptApi.get_transcript(video_id)
    formatter = TextFormatter()
    text = formatter.format_transcript(transcript)
    return text


class DataStoreService:
    def __init__(self, data_store_manager: DataStoreManager):
        self.data_store_manager = data_store_manager

    def create_data_store(self, collection: any, data_store: dict) -> str:
        if not isinstance(data_store, dict):
            raise TypeError("Data store must be a dictionary")
        data_store_id = str(uuid.uuid4())
        self.data_store_manager.create_data_store(collection, data_store_id, data_store)
        return data_store_id

    def update_data_store(self, data_store_id: str, data: dict):
        if not isinstance(data, dict):
            raise TypeError("Data must be a dictionary")
        self.data_store_manager.update_data_store(
            settings.db[settings.data_stores_collection_name], data_store_id, data
        )

    def get_data_store(self, data_store_id: str):
        return self.data_store_manager.get_data_store(
            settings.db[settings.data_stores_collection_name], data_store_id
        )
