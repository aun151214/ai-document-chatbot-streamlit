from __future__ import annotations

import os
import re
from typing import Sequence

from .retriever import RetrievedChunk


COMMON_WORDS = {
    "what", "who", "where", "when", "why", "how",
    "is", "are", "was", "were", "the", "a", "an",
    "of", "to", "in", "on", "for", "and", "or",
    "does", "do", "did", "can", "could", "would",
    "clinic", "document", "provide", "provided",
}


def extract_keywords(text: str) -> set[str]:
    words = re.findall(r"[a-zA-Z]{3,}", text.lower())
    return {word for word in words if word not in COMMON_WORDS}


def has_answer_support(question: str, chunks: Sequence[RetrievedChunk]) -> bool:
    """
    Simple safety check:
    If important words from the question are not present in the retrieved context,
    the app should avoid pretending that the answer exists.
    """
    if not chunks:
        return False

    question_keywords = extract_keywords(question)
    if not question_keywords:
        return True

    context = " ".join(chunk.text.lower() for chunk in chunks)
    matched_keywords = {word for word in question_keywords if word in context}

    return len(matched_keywords) > 0


def build_context(chunks: Sequence[RetrievedChunk]) -> str:
    context_parts = []
    for chunk in chunks:
        context_parts.append(f"Source {chunk.rank}:\n{chunk.text}")
    return "\n\n".join(context_parts)


def fallback_answer(question: str, chunks: Sequence[RetrievedChunk]) -> str:
    if not chunks:
        return "I could not find relevant information in the uploaded document."

    if not has_answer_support(question, chunks):
        return (
            "The uploaded document does not contain enough information to answer this question. "
            "Please upload a document that includes this information, or ask a question related to the uploaded content."
        )

    lines = [
        "No OpenAI API key was found, so I am showing the most relevant document passages instead of a generated answer.",
        "",
    ]

    for chunk in chunks:
        short_text = chunk.text[:700] + ("..." if len(chunk.text) > 700 else "")
        lines.append(f"Source {chunk.rank} — similarity score {chunk.score:.3f}:\n{short_text}\n")

    return "\n".join(lines)


def generate_answer_with_openai(question: str, chunks: Sequence[RetrievedChunk]) -> str:
    if not chunks:
        return "I could not find relevant information in the uploaded document."

    if not has_answer_support(question, chunks):
        return (
            "The uploaded document does not contain enough information to answer this question. "
            "Please upload a document that includes this information, or ask a question related to the uploaded content."
        )

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return fallback_answer(question, chunks)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        context = build_context(chunks)

        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            instructions=(
                "You answer questions using only the provided document context. "
                "If the answer is not in the context, say that the document does not contain enough information. "
                "Keep the answer concise and mention the relevant source numbers."
            ),
            input=f"Document context:\n{context}\n\nQuestion: {question}",
        )

        return response.output_text

    except Exception as exc:
        return (
            "The OpenAI answer could not be generated. "
            f"Reason: {exc}\n\n" + fallback_answer(question, chunks)
        )