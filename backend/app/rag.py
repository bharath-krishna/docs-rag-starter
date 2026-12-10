"""Retrieval + answer generation."""
from typing import Iterator

import chromadb

from . import config
from .embeddings import get_embedding_function

SYSTEM_PROMPT = """You are the assistant for an internal documentation site.
Answer ONLY from the documentation excerpts provided. If they don't contain the answer, say so
and point to the closest relevant pages.
- Cite pages inline as Markdown links using the exact URLs given, e.g. [Payments overview](/docs/projects/payments).
- When asked to find documents, list the matching pages with a one-line summary each.
- When asked to summarize a document, give a short summary followed by the key points.
- Be concise. Never invent URLs."""

_chroma = chromadb.PersistentClient(path=config.CHROMA_DIR)
_embed = get_embedding_function()


def _collection():
    return _chroma.get_collection(config.COLLECTION, embedding_function=_embed)


def retrieve(question: str, k: int = config.TOP_K):
    res = _collection().query(query_texts=[question], n_results=k)
    hits = []
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        hits.append({**meta, "text": doc, "score": round(1 - dist, 3)})
    return hits


def unique_sources(hits):
    """One entry per page section, best match first, for the clickable source list."""
    seen, out = set(), []
    for h in hits:
        if h["url"] in seen:
            continue
        seen.add(h["url"])
        out.append({"title": h["title"], "heading": h["heading"], "url": h["url"], "score": h["score"]})
    return out


def build_prompt(question: str, history: list[dict], hits) -> str:
    context = "\n\n---\n\n".join(f"URL: {h['url']}\n{h['text']}" for h in hits)
    convo = "\n".join(f"{m['role']}: {m['content']}" for m in history[-6:])
    return (
        f"Documentation excerpts:\n\n{context}\n\n"
        + (f"Conversation so far:\n{convo}\n\n" if convo else "")
        + f"Question: {question}"
    )


def generate(question: str, history: list[dict], hits) -> Iterator[str]:
    if not config.llm_configured():
        # No LLM configured: fall back to listing the best matching sections.
        yield "_No LLM endpoint configured, so here are the closest sections:_\n\n"
        for s in unique_sources(hits):
            label = s["title"] + (f" › {s['heading']}" if s["heading"] and s["heading"] != s["title"] else "")
            yield f"- [{label}]({s['url']})\n"
        return

    prompt = build_prompt(question, history, hits)
    if config.LLM_PROVIDER == "gemini":
        yield from _gemini(prompt)
    else:
        yield from _openai_compatible(prompt)


_openai_client = None
_model_name = config.LLM_MODEL


def _llm():
    global _openai_client, _model_name
    from openai import OpenAI
    if _openai_client is None:
        # vLLM ignores the key unless started with --api-key, but the SDK requires a value.
        _openai_client = OpenAI(base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY or "not-set")
    if not _model_name:
        _model_name = _openai_client.models.list().data[0].id  # whatever vLLM is serving
    return _openai_client, _model_name


def strip_think(chunks: Iterator[str]) -> Iterator[str]:
    """Drop <think>...</think> blocks from a token stream, even when tags are split across chunks.
    Also handles templates that start the reply inside the think block and only emit </think>."""
    buf, inside, started = "", False, False
    for piece in chunks:
        buf += piece
        while buf:
            if inside:
                end = buf.find("</think>")
                if end == -1:
                    buf = buf[-8:]  # keep a tail in case the closing tag is split
                    break
                buf, inside = buf[end + 8:].lstrip(), False
            else:
                start, end = buf.find("<think>"), buf.find("</think>")
                if end != -1 and (start == -1 or end < start) and not started:
                    buf = buf[end + 8:].lstrip()  # opening tag was in the prompt template
                    continue
                if start == -1:
                    safe = len(buf) - 8 if "<" in buf[-8:] else len(buf)
                    if safe > 0:
                        started = started or bool(buf[:safe].strip())
                        yield buf[:safe]
                        buf = buf[safe:]
                    break
                if start > 0:
                    started = started or bool(buf[:start].strip())
                    yield buf[:start]
                buf, inside = buf[start + 7:], True
    if buf and not inside:
        yield buf


def _openai_compatible(prompt: str) -> Iterator[str]:
    client, model = _llm()
    system = SYSTEM_PROMPT
    extra = {}
    if config.LLM_REASONING == "off":
        system = "/no_think\n" + system  # Nemotron's documented switch
        extra["chat_template_kwargs"] = {"enable_thinking": False}  # vLLM chat-template switch (Nemotron, Qwen3)
    extra.update(config.LLM_EXTRA_BODY)

    stream = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        temperature=config.LLM_TEMPERATURE,
        max_tokens=config.LLM_MAX_TOKENS,
        stream=True,
        extra_body=extra or None,
    )

    def tokens():
        for chunk in stream:
            # vLLM's reasoning parser puts thoughts in delta.reasoning_content; we only forward content.
            if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    yield from strip_think(tokens())


def _gemini(prompt: str) -> Iterator[str]:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=config.GEMINI_API_KEY)
    stream = client.models.generate_content_stream(
        model=config.GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, temperature=0.2),
    )
    for chunk in stream:
        if chunk.text:
            yield chunk.text
