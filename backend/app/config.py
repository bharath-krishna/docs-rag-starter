import json
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Folder holding the Docusaurus Markdown docs (same folder the site builds from).
DOCS_DIR = Path(os.getenv("DOCS_DIR", "../website/docs")).resolve()

# Where Docusaurus serves docs: routeBasePath in docusaurus.config.js ("/docs" by default).
DOCS_ROUTE_BASE = os.getenv("DOCS_ROUTE_BASE", "/docs").rstrip("/")

# Public URL of the docs site, used to build absolute links ("" keeps links relative).
SITE_URL = os.getenv("SITE_URL", "").rstrip("/")

CHROMA_DIR = os.getenv("CHROMA_DIR", "./.chroma")
COLLECTION = os.getenv("COLLECTION", "docs")

# Chunking: sections longer than this (characters) get split further.
MAX_CHUNK_CHARS = int(os.getenv("MAX_CHUNK_CHARS", "3000"))
TOP_K = int(os.getenv("TOP_K", "6"))

# LLM. "openai" = any OpenAI-compatible /v1/chat/completions endpoint
# (OpenAI, vLLM, Ollama, LiteLLM, Azure OpenAI proxy, ...). "gemini" = Google Gemini API.
# With no endpoint configured the API still works: it lists the matching sections instead of an answer.
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "")          # e.g. http://my-vllm:8000/v1
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "")               # empty = first model the endpoint lists at /models
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "1024"))

# Reasoning models (Nemotron, Qwen3, ...): off by default, since docs Q&A doesn't need it and it's much faster.
#   LLM_REASONING=off  -> sends chat_template_kwargs.enable_thinking=false and "/no_think" in the system prompt
#   LLM_REASONING=on   -> leaves reasoning on; <think> blocks are still filtered out of the answer
#   LLM_REASONING=none -> sends nothing extra (for models without a reasoning switch)
LLM_REASONING = os.getenv("LLM_REASONING", "off")
# Any extra request body fields, as JSON, merged last, e.g. {"top_p": 0.9}
LLM_EXTRA_BODY = json.loads(os.getenv("LLM_EXTRA_BODY", "{}") or "{}")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Embeddings: local | openai | gemini. "openai" calls /v1/embeddings on EMBEDDING_BASE_URL
# (defaults to LLM_BASE_URL). Re-run ingest after changing.
EMBEDDINGS = os.getenv("EMBEDDINGS", "local")
EMBEDDING_BASE_URL = os.getenv("EMBEDDING_BASE_URL", "") or LLM_BASE_URL
EMBEDDING_API_KEY = os.getenv("EMBEDDING_API_KEY", "") or LLM_API_KEY
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "")


def llm_configured() -> bool:
    if LLM_PROVIDER == "gemini":
        return bool(GEMINI_API_KEY)
    return bool(LLM_BASE_URL)

ALLOWED_ORIGINS = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")]
