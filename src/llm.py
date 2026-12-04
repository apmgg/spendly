import os


class LLMClient:
    def __init__(self, *, post, endpoint, model):
        self._api_key = os.environ["FACTCHAT_API_KEY"]
        self._post = post
        self._endpoint = endpoint
        self._model = model

    def extract(self, text):
        response = self._post(
            self._endpoint,
            headers={"Authorization": f"Bearer {self._api_key}"},
            json={
                "model": self._model,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "지출 내역을 item, amount, category 필드가 있는 "
                            "JSON 배열로 반환하세요. amount는 원 단위 정수, "
                            "category는 식비, 생활비, 의료, 교육 중 하나입니다."
                        ),
                    },
                    {"role": "user", "content": text},
                ],
            },
            timeout=10,
        )
        if response.status_code != 200:
            raise RuntimeError(f"LLM 요청 실패: HTTP {response.status_code}")

        content = response.json()["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError("LLM 응답 내용이 비어 있거나 문자열이 아닙니다.")

        return content
