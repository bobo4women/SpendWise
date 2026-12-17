
import pytest

import main


@pytest.fixture(autouse=True)
def clean_transactions():
    main.transactions.clear()
    yield
    main.transactions.clear()


def test_add_income():
    main.add_transaction("Зарплата", 100000, "Работа", "income")

    assert len(main.transactions) == 1
    assert main.transactions[0]["title"] == "Зарплата"
    assert main.transactions[0]["amount"] == 100000
    assert main.transactions[0]["type"] == "income"


def test_add_expense():
    main.add_transaction("Продукты", 5000, "Еда", "expense")

    assert len(main.transactions) == 1
    assert main.transactions[0]["type"] == "expense"


def test_delete_transaction():
    main.transactions.append({
        "id": 123,
        "title": "Покупка",
        "amount": 1000,
        "category": "Еда",
        "type": "expense",
        "date": "2026-12-17"
    })

    result = main.delete_transaction(123)

    assert result is True
    assert len(main.transactions) == 0


def test_delete_missing_transaction():
    result = main.delete_transaction(999)

    assert result is False


def test_calculate_income():
    main.transactions.extend([
        {"id": 1, "amount": 100000, "type": "income"},
        {"id": 2, "amount": 5000, "type": "expense"},
        {"id": 3, "amount": 20000, "type": "income"}
    ])

    assert main.calculate_income() == 120000


def test_calculate_expenses():
    main.transactions.extend([
        {"id": 1, "amount": 100000, "type": "income"},
        {"id": 2, "amount": 5000, "type": "expense"},
        {"id": 3, "amount": 3000, "type": "expense"}
    ])

    assert main.calculate_expenses() == 8000


def test_calculate_balance():
    main.transactions.extend([
        {"id": 1, "amount": 100000, "type": "income"},
        {"id": 2, "amount": 15000, "type": "expense"}
    ])

    assert main.calculate_balance() == 85000


def test_calculate_categories():
    main.transactions.extend([
        {"id": 1, "amount": 5000, "category": "Еда", "type": "expense"},
        {"id": 2, "amount": 3000, "category": "Еда", "type": "expense"},
        {"id": 3, "amount": 2000, "category": "Транспорт", "type": "expense"},
        {"id": 4, "amount": 100000, "category": "Работа", "type": "income"}
    ])

    result = main.calculate_categories()

    assert result == {
        "Еда": 8000,
        "Транспорт": 2000
    }
