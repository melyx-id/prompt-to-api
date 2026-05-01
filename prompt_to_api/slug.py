"""Tiny prompt → endpoint name + system-prompt deriver.

Rule-based, no LLM needed. Keeps the tool zero-friction at generation time.
"""

from __future__ import annotations

import re

STOPWORDS = {
    "a", "an", "the", "of", "for", "to", "from", "with", "and", "or", "in",
    "on", "at", "by", "is", "are", "be", "this", "that", "these", "those",
    "as", "into", "your", "my", "our", "their", "any", "some", "post", "based",
    "given", "user", "users", "please", "would", "should", "can", "will",
}

VERB_HINTS = (
    "generate", "create", "make", "summarize", "summarise", "translate",
    "rewrite", "extract", "classify", "answer", "explain", "convert",
    "improve", "draft", "write", "review", "compose",
)


def derive_endpoint(prompt: str, max_words: int = 4) -> str:
    """Return a kebab-case endpoint slug like 'generate-blog'."""
    words = re.findall(r"[a-zA-Z]+", prompt.lower())
    if not words:
        return "generate"

    verb = next((w for w in words if w in VERB_HINTS), None)
    rest = [w for w in words if w not in STOPWORDS and w != verb]

    parts: list[str] = []
    if verb:
        parts.append(verb)
    seen = set(parts)
    for w in rest:
        if w in seen:
            continue
        parts.append(w)
        seen.add(w)
        if len(parts) >= max_words:
            break

    if not parts:
        parts = ["generate"]
    return "-".join(parts)


def derive_title(endpoint: str) -> str:
    return " ".join(p.capitalize() for p in endpoint.split("-"))


def derive_function_name(endpoint: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", endpoint.lower()).strip("_") or "handler"


def derive_system_prompt(prompt: str) -> str:
    """Lightly tidy the user prompt into something usable as `system` content."""
    p = prompt.strip()
    if not p:
        return "You are a helpful assistant."
    p = p[0].upper() + p[1:]
    if p[-1] not in ".!?":
        p += "."
    return (
        "You are a focused API assistant. " + p + " "
        "Reply with the requested content only — no preamble, no apologies."
    )
