from unittest.mock import Mock

from llm import LLMClient


def test_successful_response(monkeypatch):
    monkeypatch.setenv("FACTCHAT_API_KEY", "fake-test-key")
    body = '[{"item":"버거킹","amount":6800,"category":"식비"}]'

    response = Mock(status_code=200)
    response.json.return_value = {
        "choices": [{"message": {"content": body}}],
    }
    post = Mock(return_value=response)

    client = LLMClient(post=post, endpoint="https://example.invalid/chat", model="test-model")

    assert client.extract("버거킹 6800원") == body
    post.assert_called_once()
