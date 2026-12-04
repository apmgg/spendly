import json
import re


def _parse_amount(amount):
    if type(amount) is int:
        return amount
    if not isinstance(amount, str):
        raise ValueError("금액은 정수 또는 원 단위 문자열이어야 합니다.")

    text = amount.strip().removesuffix("원").replace(",", "").strip()
    if re.fullmatch(r"[0-9]+", text):
        return int(text)

    match = re.fullmatch(
        r"(?:(?P<man>[0-9]+)만)?(?:(?P<cheon>[0-9]+)천)?(?P<rest>[0-9]*)",
        text,
    )
    if not match or not text:
        raise ValueError(f"지원하지 않는 금액 형식: {amount!r}")

    return (
        int(match["man"] or 0) * 10000
        + int(match["cheon"] or 0) * 1000
        + int(match["rest"] or 0)
    )


def parse_llm_response(response):
    records = json.loads(response)
    if not isinstance(records, list):
        raise ValueError("LLM 응답은 JSON 배열이어야 합니다.")

    parsed = []
    for record in records:
        if not isinstance(record, dict) or "amount" not in record:
            raise ValueError("지출 항목에 금액이 필요합니다.")
        parsed.append({**record, "amount": _parse_amount(record["amount"])})

    return parsed
