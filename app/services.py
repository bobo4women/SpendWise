"""Сервисный слой для работы с финансовыми транзакциями."""

from datetime import date
from math import isfinite

from app.models import Transaction
from app.storage import JSONStorage


class TransactionService:
    """Управляет операциями с финансовыми транзакциями."""

    def __init__(self, storage: JSONStorage) -> None:
        """Инициализирует сервис и загружает транзакции."""
        self.storage = storage
        self.transactions = storage.load()

    def add_transaction(
        self,
        title: str,
        amount: float,
        category: str,
        transaction_type: str,
    ) -> Transaction:
        """Добавляет новую транзакцию после проверки данных."""
        if not title.strip() or not isfinite(amount) or amount <= 0:
            raise ValueError("Некорректные данные")

        if transaction_type not in {"income", "expense"}:
            raise ValueError("Неизвестный тип транзакции")

        new_id = (
            max(
                (item.id for item in self.transactions),
                default=0,
            )
            + 1
        )

        transaction = Transaction(
            id=new_id,
            title=title.strip(),
            amount=amount,
            category=category.strip() or "Другое",
            type=transaction_type,
            date=date.today().strftime("%Y-%m-%d"),
        )

        updated = [*self.transactions, transaction]
        self.storage.save(updated)
        self.transactions = updated

        return transaction

    def delete_transaction(self, transaction_id: int) -> bool:
        """Удаляет транзакцию по идентификатору."""
        for transaction in self.transactions:
            if transaction.id == transaction_id:
                updated = self.transactions.copy()
                updated.remove(transaction)
                self.storage.save(updated)
                self.transactions = updated
                return True

        return False

    def calculate_income(self) -> float:
        """Возвращает общую сумму доходов."""
        return sum(item.amount for item in self.transactions if item.type == "income")

    def calculate_expenses(self) -> float:
        """Возвращает общую сумму расходов."""
        return sum(item.amount for item in self.transactions if item.type == "expense")

    def calculate_balance(self) -> float:
        """Вычисляет баланс доходов и расходов."""
        return self.calculate_income() - self.calculate_expenses()

    def calculate_categories(self) -> dict[str, float]:
        """Подсчитывает расходы по категориям."""
        result: dict[str, float] = {}

        for item in self.transactions:
            if item.type == "expense":
                result[item.category] = result.get(item.category, 0) + item.amount

        return result

    def get_sorted_transactions(self) -> list[Transaction]:
        """Возвращает транзакции, отсортированные по дате."""
        return sorted(
            self.transactions,
            key=lambda item: item.date,
            reverse=True,
        )

    def _save(self) -> None:
        """Сохраняет текущий список транзакций."""
        self.storage.save(self.transactions)
