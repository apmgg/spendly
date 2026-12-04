import csv
from pathlib import Path

from validator import validate_record


def save_expenses(path, expenses):
    valid = [expense for expense in expenses if validate_record(expense) is None]
    if not valid:
        return

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)  
    needs_header = not path.exists() or path.stat().st_size == 0

    with path.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["item", "amount", "category"],
            extrasaction="ignore",
        )
        if needs_header:
            writer.writeheader()
        writer.writerows(valid)
