"""Модуль диспетчеризации операций с финансовыми транзакциями."""

from collections.abc import Callable
from typing import Any

from app.services import TransactionService


class OperationDispatcher:  # pylint: disable=too-few-public-methods
    """Выбирает и выполняет обработчик нужной операции."""

    def __init__(self, service: TransactionService) -> None:
        """Создаёт диспетчер и регистрирует доступные операции."""
        self.service = service

        self.operations: dict[str, Callable[..., Any]] = {
            "add_income": self._add_income,
            "add_expense": self._add_expense,
            "delete": self._delete,
            "income": service.calculate_income,
            "expenses": service.calculate_expenses,
            "balance": service.calculate_balance,
            "categories": service.calculate_categories,
        }

    def dispatch(self, operation: str, **kwargs: Any) -> Any:
        """Находит обработчик и выполняет указанную операцию."""
        handler = self.operations.get(operation)

        if handler is None:
            return "Неизвестная операция"

        return handler(**kwargs)

    def _add_income(self, **kwargs: Any) -> str:
        """Добавляет новую операцию дохода."""
        self.service.add_transaction(
            kwargs["title"],
            kwargs["amount"],
            kwargs["category"],
            "income",
        )
        return "Доход добавлен"

    def _add_expense(self, **kwargs: Any) -> str:
        """Добавляет новую операцию расхода."""
        self.service.add_transaction(
            kwargs["title"],
            kwargs["amount"],
            kwargs["category"],
            "expense",
        )
        return "Расход добавлен"

    def _delete(self, **kwargs: Any) -> str:
        """Удаляет транзакцию по её идентификатору."""
        deleted = self.service.delete_transaction(kwargs["transaction_id"])

        return "Транзакция удалена" if deleted else "Транзакция не найдена"
