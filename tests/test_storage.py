import csv

from storage import save_expenses


def test_save_csv(tmp_path):
    path = tmp_path / "expenses.csv"
    expenses = [{"item": "버거킹", "amount": 6800, "category": "식비"}]

    save_expenses(path, expenses)

    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))

    assert rows == [{"item": "버거킹", "amount": "6800", "category": "식비"}]
