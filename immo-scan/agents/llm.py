"""Sélection centralisée du backend LLM (Mistral cloud ou Ollama local).

renvoie un ``ChatModel`` Langchain selon la variable d'environnement
``LLM_BACKEND``. Changer de fournisseur ne change qu'une ligne de config ``.env``.
"""
from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()


def get_llm(temperature: float = 0):
    """Renvoie le chat model configuré via ``LLM_BACKEND`` (mistral | ollama).

    - ``mistral``  : ChatMistralAI, modèle ``MISTRAL_MODEL`` (def. mistral-small-latest),
      nécessite ``MISTRAL_API_KEY``.
    - ``ollama``   : ChatOllama local, modèle ``OLLAMA_MODEL`` (def. qwen2.5:3b).
    """
    backend = os.getenv("LLM_BACKEND", "mistral").lower()

    if backend == "mistral":
        from langchain_mistralai import ChatMistralAI

        return ChatMistralAI(
            model=os.getenv("MISTRAL_MODEL", "mistral-small-latest"),
            temperature=temperature,
        )

    if backend == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
            temperature=temperature,
        )

    raise ValueError(
        "LLM_BACKEND inconnu : {!r}. Utilise 'mistral' ou 'ollama'.".format(backend)
    )
