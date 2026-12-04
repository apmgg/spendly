from calculator import total


def test_total():
    expenses = [
        {"item": "버거킹", "amount": 6800, "category": "식비"},
        {"item": "이마트", "amount": 34000, "category": "생활비"},
        {"item": "병원", "amount": 10000, "category": "의료"},
        {"item": "스카", "amount": 60000, "category": "교육"},
    ]

    assert total(expenses) == 110800