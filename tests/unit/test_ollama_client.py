"""The server key goes to the LLM server only, never to a separate embedding server."""
from app.core.config import Settings
from app.llm.ollama import OllamaClient


def make(**kw) -> OllamaClient:
    return OllamaClient(Settings(_env_file=None, jwt_secret="x" * 32, database_url="postgresql+asyncpg://u@h/d",
                                 **{"ollama_base_url": "http://llm:1", "ollama_api_key": "", "embedding_base_url": "",
                                    **kw}))


def test_no_key_by_default():
    c = make()
    assert "authorization" not in c._client.headers
    assert c._embed_client is c._client


def test_key_is_not_sent_to_the_embedding_server():
    c = make(ollama_api_key="k", embedding_base_url="http://embed:2")
    assert c._client.headers["authorization"] == "Bearer k"
    assert "authorization" not in c._embed_client.headers
    assert str(c._embed_client.base_url).startswith("http://embed:2")


def test_key_is_hidden_when_settings_are_printed():
    assert "sk-secret" not in repr(make(ollama_api_key="sk-secret").s)
