from importlib import import_module

from app.core.config import settings


class LLMDependencyError(RuntimeError):
    """Raised when a configured LLM provider package is unavailable."""


class LLMInvocationError(RuntimeError):
    """Raised when every configured LLM provider fails."""


class FallbackChatModel:
    def __init__(self, providers, bind_calls=None):
        self.providers = providers
        self.bind_calls = bind_calls or []

    def _build_model(self, provider):
        model = provider["factory"]()
        for method_name, args, kwargs in self.bind_calls:
            model = getattr(model, method_name)(*args, **kwargs)
        return model

    async def ainvoke(self, *args, **kwargs):
        errors = []

        for provider in self.providers:
            try:
                model = self._build_model(provider)
                return await model.ainvoke(*args, **kwargs)
            except Exception as exc:
                errors.append(f"{provider['name']}: {exc}")

        joined_errors = " | ".join(errors)
        raise LLMInvocationError(f"All configured LLM providers failed: {joined_errors}")

    def invoke(self, *args, **kwargs):
        errors = []

        for provider in self.providers:
            try:
                model = self._build_model(provider)
                return model.invoke(*args, **kwargs)
            except Exception as exc:
                errors.append(f"{provider['name']}: {exc}")

        joined_errors = " | ".join(errors)
        raise LLMInvocationError(f"All configured LLM providers failed: {joined_errors}")

    def bind_tools(self, tools, **kwargs):
        return FallbackChatModel(
            self.providers,
            self.bind_calls + [("bind_tools", (tools,), kwargs)],
        )


def _create_mistral_model():
    try:
        chat_mistral_ai = import_module("langchain_mistralai").ChatMistralAI
    except ModuleNotFoundError as exc:
        raise LLMDependencyError(
            "Mistral support requires the `langchain-mistralai` package."
        ) from exc

    return chat_mistral_ai(
        api_key=settings.MISTRAL_API_KEY,
        model=settings.MISTRAL_MODEL,
    )


def _create_grok_model():
    try:
        chat_open_ai = import_module("langchain_openai").ChatOpenAI
    except ModuleNotFoundError as exc:
        raise LLMDependencyError(
            "Grok support requires the `langchain-openai` package."
        ) from exc

    return chat_open_ai(
        api_key=settings.GROK_API_KEY,
        base_url=settings.GROK_BASE_URL,
        model=settings.GROK_MODEL,
    )


def _create_groq_model():
    try:
        chat_groq = import_module("langchain_groq").ChatGroq
    except ModuleNotFoundError as exc:
        raise LLMDependencyError(
            "Groq support requires the `langchain-groq` package."
        ) from exc

    return chat_groq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL,
    )


def _get_fallback_providers():
    providers = {
        "mistral": {"name": "mistral", "factory": _create_mistral_model},
        "grok": {"name": "grok", "factory": _create_grok_model},
        "groq": {"name": "groq", "factory": _create_groq_model},
    }

    if settings.LLM_PROVIDER == "groq":
        return [providers["groq"], providers["mistral"]]
    if settings.LLM_PROVIDER == "mistral":
        return [providers["mistral"], providers["groq"]]
    if settings.LLM_PROVIDER == "grok":
        return [providers["grok"]]

    raise ValueError(f"Unsupported LLM provider: {settings.LLM_PROVIDER}")


def get_llm():
    return FallbackChatModel(_get_fallback_providers())
