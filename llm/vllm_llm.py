"""vLLM OpenAI-compatible LLM client."""

from llm.openai_llm import OpenAILLM


class VLLMLLM(OpenAILLM):
    """LLM client for vLLM endpoints using the OpenAI-compatible protocol.

    Reuses all chat and conversion logic from ``OpenAILLM``. Only ``base_url``
    and ``model`` are expected to differ from a standard OpenAI deployment.
    """

    def __init__(self, base_url: str, model: str, api_key: str = "EMPTY") -> None:
        """Initialize a vLLM-backed LLM client.

        Args:
            base_url: Base URL of the vLLM OpenAI-compatible server.
            model: Model name served by vLLM.
            api_key: API key accepted by the OpenAI SDK (often unused by vLLM).
        """
        super().__init__(api_key=api_key, base_url=base_url, model=model)
