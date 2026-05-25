"""LLM Configuration Factory - Multi-model agnostic provider."""

from langchain_core.language_models.chat_models import BaseChatModel


def get_llm(provider: str, model_name: str, api_key: str, **kwargs) -> BaseChatModel:
    """Create and return a LangChain ChatModel based on the selected provider.

    Args:
        provider: One of 'openai', 'anthropic', 'azure_openai'
        model_name: Model identifier (e.g., 'gpt-4o', 'claude-3-sonnet-20240229')
        api_key: API key for the provider
        **kwargs: Additional provider-specific parameters (e.g., azure_endpoint, api_version)

    Returns:
        A configured BaseChatModel instance

    Raises:
        ValueError: If provider is unsupported or api_key is missing
    """
    if not api_key or not api_key.strip():
        raise ValueError(f"API key is required for provider '{provider}'")

    provider = provider.lower().strip()

    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model_name,
            api_key=api_key,
            temperature=kwargs.get("temperature", 0),
        )

    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=model_name,
            api_key=api_key,
            temperature=kwargs.get("temperature", 0),
        )

    elif provider == "azure_openai":
        from langchain_openai import AzureChatOpenAI

        azure_endpoint = kwargs.get("azure_endpoint")
        api_version = kwargs.get("api_version", "2024-06-01")

        if not azure_endpoint:
            raise ValueError("azure_endpoint is required for Azure OpenAI provider")

        return AzureChatOpenAI(
            azure_deployment=model_name,
            api_key=api_key,
            azure_endpoint=azure_endpoint,
            api_version=api_version,
            temperature=kwargs.get("temperature", 0),
        )

    else:
        raise ValueError(
            f"Unsupported provider: '{provider}'. "
            f"Supported: 'openai', 'anthropic', 'azure_openai'"
        )


# Default model names per provider
DEFAULT_MODELS = {
    "openai": "gpt-4o",
    "anthropic": "claude-sonnet-4-20250514",
    "azure_openai": "gpt-4o",
}

PROVIDER_DISPLAY_NAMES = {
    "openai": "OpenAI",
    "anthropic": "Anthropic",
    "azure_openai": "Azure OpenAI",
}
