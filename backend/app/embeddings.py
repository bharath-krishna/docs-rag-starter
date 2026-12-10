"""Embedding function shared by the indexer and the query path (they must match).

EMBEDDINGS=local   Chroma's built-in all-MiniLM-L6-v2 (ONNX on CPU, downloads ~80MB once)
EMBEDDINGS=openai  any OpenAI-compatible /v1/embeddings endpoint (EMBEDDING_BASE_URL, EMBEDDING_MODEL)
EMBEDDINGS=gemini  Gemini embedding API (GEMINI_API_KEY)
"""
from chromadb.utils import embedding_functions

from . import config


class OpenAICompatibleEmbeddings(embedding_functions.EmbeddingFunction):
    def __init__(self):
        from openai import OpenAI
        if not (config.EMBEDDING_BASE_URL and config.EMBEDDING_MODEL):
            raise RuntimeError("EMBEDDINGS=openai needs EMBEDDING_BASE_URL (or LLM_BASE_URL) and EMBEDDING_MODEL")
        self.client = OpenAI(base_url=config.EMBEDDING_BASE_URL, api_key=config.EMBEDDING_API_KEY or "not-set")
        self.model = config.EMBEDDING_MODEL

    def __call__(self, input):
        res = self.client.embeddings.create(model=self.model, input=list(input))
        return [d.embedding for d in res.data]


class GeminiEmbeddings(embedding_functions.EmbeddingFunction):
    def __init__(self, model: str = "gemini-embedding-001"):
        from google import genai
        self.client = genai.Client(api_key=config.GEMINI_API_KEY)
        self.model = model

    def __call__(self, input):
        res = self.client.models.embed_content(model=self.model, contents=list(input))
        return [e.values for e in res.embeddings]


def get_embedding_function():
    if config.EMBEDDINGS == "openai":
        return OpenAICompatibleEmbeddings()
    if config.EMBEDDINGS == "gemini":
        return GeminiEmbeddings()
    return embedding_functions.DefaultEmbeddingFunction()
