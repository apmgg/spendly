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

def demo_extract(text):
    import json
    import re

    categories = {
        "버거킹": "식비",
        "이마트": "생활비",
        "병원": "의료",
        "스카": "교육",
    }
    records = []

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue

        match = re.fullmatch(r"(.+?)\s+([0-9][0-9,만천]*원?)", line)
        if not match:
            raise ValueError("한 줄에 항목과 금액을 적어주세요. 예: 버거킹 6800원")

        item, amount = match.groups()
        item = item.removesuffix(" 결제").strip()
        category = next(
            (value for keyword, value in categories.items() if keyword in item),
            "생활비",
        )
        records.append({"item": item, "amount": amount, "category": category})

    return json.dumps(records, ensure_ascii=False)
