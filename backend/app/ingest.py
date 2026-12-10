"""Index the Docusaurus docs folder into Chroma.

Each Markdown file is split on headings, so every chunk is one section and
carries a link straight to it: /docs/<doc-path>#<heading-anchor>.

Run:  python -m app.ingest            (full rebuild)
"""
import re
import sys
from pathlib import Path

import chromadb
import frontmatter

from . import config
from .embeddings import get_embedding_function

NUMBER_PREFIX = re.compile(r"^\d+\s*[-_.]+\s*")
HEADING = re.compile(r"^(#{1,4})\s+(.+?)\s*$")
EXPLICIT_ID = re.compile(r"\s*\{#([\w-]+)\}\s*$")


def slugify(text: str) -> str:
    """Approximates github-slugger, which Docusaurus uses for heading anchors."""
    text = re.sub(r"<[^>]+>", "", text)           # inline html
    text = re.sub(r"`([^`]*)`", r"\1", text)      # inline code
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)  # links
    text = text.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def doc_url(path: Path, meta: dict) -> str:
    """Rebuild the URL Docusaurus gives this file (handles slug, id, number prefixes, index pages)."""
    rel = path.relative_to(config.DOCS_DIR).with_suffix("")
    if meta.get("slug"):
        slug = str(meta["slug"])
        if slug.startswith("/"):
            return config.SITE_URL + config.DOCS_ROUTE_BASE + slug
        parts = [NUMBER_PREFIX.sub("", p) for p in rel.parts[:-1]] + [slug]
        return config.SITE_URL + config.DOCS_ROUTE_BASE + "/" + "/".join(parts)

    parts = [NUMBER_PREFIX.sub("", p) for p in rel.parts]
    if meta.get("id"):
        parts[-1] = str(meta["id"])
    # index.md, README.md and <folder>/<folder>.md become the folder's own page
    if len(parts) and (parts[-1].lower() in ("index", "readme") or (len(parts) > 1 and parts[-1] == parts[-2])):
        parts = parts[:-1]
    return config.SITE_URL + config.DOCS_ROUTE_BASE + ("/" + "/".join(parts) if parts else "/")


def split_sections(body: str):
    """Yield (heading, anchor, text) for each heading section; code fences are respected."""
    heading, anchor, lines, in_fence = None, "", [], False
    for line in body.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        m = None if in_fence else HEADING.match(line)
        if m:
            if "".join(lines).strip():
                yield heading, anchor, "\n".join(lines).strip()
            raw = m.group(2)
            explicit = EXPLICIT_ID.search(raw)
            heading = EXPLICIT_ID.sub("", raw)
            anchor = explicit.group(1) if explicit else slugify(heading)
            lines = [line if not explicit else EXPLICIT_ID.sub("", line)]
        else:
            lines.append(line)
    if "".join(lines).strip():
        yield heading, anchor, "\n".join(lines).strip()


def split_long(text: str, limit: int):
    """Split an oversized section on paragraph breaks."""
    if len(text) <= limit:
        return [text]
    out, buf = [], ""
    for para in text.split("\n\n"):
        if buf and len(buf) + len(para) > limit:
            out.append(buf.strip())
            buf = ""
        buf += para + "\n\n"
    if buf.strip():
        out.append(buf.strip())
    return out


def build_chunks():
    files = sorted(p for p in config.DOCS_DIR.rglob("*") if p.suffix in (".md", ".mdx"))
    for path in files:
        post = frontmatter.load(path)
        if post.get("draft") or post.get("unlisted"):
            continue
        url = doc_url(path, post.metadata)
        title = str(post.get("title") or "")
        rel = str(path.relative_to(config.DOCS_DIR))
        for i, (heading, anchor, text) in enumerate(split_sections(post.content)):
            if heading and not title and text.startswith("# "):
                title = heading  # first H1 is the page title when front matter has none
            for j, piece in enumerate(split_long(text, config.MAX_CHUNK_CHARS)):
                link = url if (not anchor or text.startswith("# ")) else f"{url}#{anchor}"
                yield {
                    "id": f"{rel}::{i}::{j}",
                    "text": f"{title or path.stem} > {heading or ''}\n\n{piece}",
                    "meta": {
                        "title": title or path.stem,
                        "heading": heading or "",
                        "url": link,
                        "path": rel,
                    },
                }


def main():
    if not config.DOCS_DIR.exists():
        sys.exit(f"Docs folder not found: {config.DOCS_DIR}")
    client = chromadb.PersistentClient(path=config.CHROMA_DIR)
    try:
        client.delete_collection(config.COLLECTION)
    except Exception:
        pass
    col = client.create_collection(config.COLLECTION, metadata={"hnsw:space": "cosine"},
                                   embedding_function=get_embedding_function())

    chunks = list(build_chunks())
    for start in range(0, len(chunks), 100):
        batch = chunks[start:start + 100]
        col.add(
            ids=[c["id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[c["meta"] for c in batch],
        )
    docs = len({c["meta"]["path"] for c in chunks})
    print(f"Indexed {len(chunks)} sections from {docs} documents in {config.DOCS_DIR}")


if __name__ == "__main__":
    main()
