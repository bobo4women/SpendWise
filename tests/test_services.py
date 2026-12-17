import pytest

from app.models import Transaction
from app.services import TransactionService
from app.storage import JSONStorage
from app.strategies import OperationDispatcher


@pytest.fixture
def service(tmp_path):
    storage = JSONStorage(tmp_path / "transactions.json")
    transaction_service = TransactionService(storage)
    transaction_service.transactions.clear()
    return transaction_service


def test_add_income(service):
    transaction = service.add_transaction("Зарплата", 1000, "Работа", "income")

    assert transaction.title == "Зарплата"
    assert transaction.amount == 1000
    assert transaction.type == "income"


def test_add_expense(service):
    transaction = service.add_transaction("Продукты", 300, "Еда", "expense")

    assert transaction.type == "expense"
    assert transaction.amount == 300


def test_add_transaction_invalid_amount(service):
    with pytest.raises(ValueError):
        service.add_transaction("Ошибка", 0, "Тест", "income")


def test_add_transaction_invalid_type(service):
    with pytest.raises(ValueError):
        service.add_transaction("Ошибка", 100, "Тест", "unknown")


def test_delete_transaction(service):
    transaction = service.add_transaction("Покупка", 200, "Еда", "expense")

    assert service.delete_transaction(transaction.id) is True
    assert service.transactions == []


def test_delete_missing_transaction(service):
    assert service.delete_transaction(999) is False


def test_calculate_income(service):
    service.add_transaction("Зарплата", 1000, "Работа", "income")
    service.add_transaction("Подарок", 500, "Другое", "income")

    assert service.calculate_income() == 1500


def test_calculate_expenses(service):
    service.add_transaction("Еда", 300, "Продукты", "expense")
    service.add_transaction("Такси", 200, "Транспорт", "expense")

    assert service.calculate_expenses() == 500


def test_calculate_balance(service):
    service.add_transaction("Зарплата", 1000, "Работа", "income")
    service.add_transaction("Еда", 300, "Продукты", "expense")

    assert service.calculate_balance() == 700


def test_transaction_model():
    transaction = Transaction(
        id=1,
        title="Тест",
        amount=100,
        category="Другое",
        type="income",
        date="2026-12-17",
    )

    data = transaction.to_dict()

    assert data["title"] == "Тест"
    assert data["amount"] == 100
    assert Transaction.from_dict(data) == transaction


def test_dispatcher_balance(service):
    dispatcher = OperationDispatcher(service)

    service.add_transaction("Зарплата", 1000, "Работа", "income")
    service.add_transaction("Еда", 300, "Продукты", "expense")

    assert dispatcher.dispatch("balance") == 700
