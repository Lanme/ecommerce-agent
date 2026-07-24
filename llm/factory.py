"""Factory for constructing LLM clients from application config."""

from typing import Any, Protocol

from llm.base import BaseLLM
from llm.openai_llm import OpenAILLM
from llm.vllm_llm import VLLMLLM
from llm.config import settings

def create_llm():

    if settings.LLM_PROVIDER == "openai" or "openai_compatible":

        return OpenAILLM(
            api_key=settings.API_KEY,
            base_url=settings.BASE_URL,
            model=settings.MODEL_NAME,
        )


    if settings.LLM_PROVIDER == "vllm":

        return VLLMLLM(
            api_key=settings.API_KEY,
            base_url=settings.BASE_URL,
            model=settings.MODEL_NAME,
        )

    raise ValueError(
        f"Unsupported LLM provider: {settings.LLM_PROVIDER}"
    )
