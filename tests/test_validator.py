from validator import validate_record


def test_invalid_category():
    expense = {"item": "버거킹", "amount": 6800, "category": "미등록"}

    assert validate_record(expense) == "invalid_category"
