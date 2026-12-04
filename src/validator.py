CATEGORIES = ("식비", "생활비", "의료", "교육")


def validate_record(record):
    if not isinstance(record, dict):
        return "invalid_record"

    if not {"item", "amount", "category"}.issubset(record):
        return "invalid_record"

    item = record["item"]
    if not isinstance(item, str) or not item.strip():
        return "invalid_record"

    amount = record["amount"]
    if type(amount) is not int or amount <= 0:
        return "invalid_amount"

    if record["category"] not in CATEGORIES:
        return "invalid_category"

    return None
