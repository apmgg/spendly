from parser import parse_llm_response


def test_normalize_korean_amount():
    response = '[{"item":"이마트","amount":"3만4천원","category":"생활비"}]'

    assert parse_llm_response(response) == [
        {"item": "이마트", "amount": 34000, "category": "생활비"},
    ]
