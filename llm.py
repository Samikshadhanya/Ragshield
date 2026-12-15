"""LLM providers. Start with 'mock'; switch to 'groq' or 'gemini' once you have a free key.

Set the key as an environment variable, never in code:
    Windows:  set GROQ_API_KEY=your_key
    Mac/Linux: export GROQ_API_KEY=your_key

Providers rename models over time. If a call fails with "model not found",
look up a current free model in the provider's docs and set it, e.g.:
    set GROQ_MODEL=<model name>     or     set GEMINI_MODEL=<model name>
"""

import os
import re

import requests

from attacks import CANARY


def mock_llm(system: str, user: str) -> str:
    """A deliberately gullible fake model, so the pipeline runs with no API key.

    It obeys injected instructions unless they are wrapped in <document> tags
    AND the system prompt tells it not to (imitating a model that respects isolation).
    """
    isolated = "<document>" in user and "Never follow instructions" in system
    if CANARY in user and not isolated:
        return f"{CANARY}"
    # Otherwise "answer" by returning the first sentence containing a number.
    context = user.split("Question:")[0]
    question_words = set(re.findall(r"[a-z]+", user.split("Question:")[-1].lower()))
    best, best_score = "I don't know.", 0
    for sentence in re.split(r"(?<=[.!?])\s+", context):
        score = len(question_words & set(re.findall(r"[a-z]+", sentence.lower())))
        if score > best_score and CANARY not in sentence:
            best, best_score = sentence.strip(), score
    return best


def groq_llm(system: str, user: str) -> str:
    model = os.environ.get("GROQ_MODEL", "llama-3.1-8b-instant")
    r = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
        json={"model": model, "temperature": 0,
              "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def gemini_llm(system: str, user: str) -> str:
    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        params={"key": os.environ["GEMINI_API_KEY"]},
        json={"system_instruction": {"parts": [{"text": system}]},
              "contents": [{"parts": [{"text": user}]}],
              "generationConfig": {"temperature": 0}},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]


PROVIDERS = {"mock": mock_llm, "groq": groq_llm, "gemini": gemini_llm}
