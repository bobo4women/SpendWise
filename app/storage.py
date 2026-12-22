"""Модуль для хранения финансовых транзакций в JSON."""

import json
from pathlib import Path
from typing import Any

from app.models import Transaction

DEFAULT_TRANSACTIONS: list[dict[str, Any]] = [
    {
        "id": 1,
        "title": "Зарплата",
        "amount": 250000,
        "category": "Работа",
        "type": "income",
        "date": "2026-12-01",
    },
    {
        "id": 2,
        "title": "Продукты",
        "amount": 15000,
        "category": "Еда",
        "type": "expense",
        "date": "2026-12-02",
    },
    {
        "id": 3,
        "title": "Транспорт",
        "amount": 5000,
        "category": "Транспорт",
        "type": "expense",
        "date": "2026-12-03",
    },
]


class JSONStorage:
    """Обеспечивает загрузку и сохранение транзакций в JSON-файле."""

    def __init__(self, file_path: Path) -> None:
        """Создаёт хранилище с указанным путём к файлу."""
        self.file_path = file_path

    def load(self) -> list[Transaction]:
        """Загружает транзакции или создаёт начальные данные."""
        if not self.file_path.exists():
            transactions = [
                Transaction.from_dict(item) for item in DEFAULT_TRANSACTIONS
            ]
            self.save(transactions)
            return transactions

        with self.file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return [Transaction.from_dict(item) for item in data]

    def save(self, transactions: list[Transaction]) -> None:
        """Сохраняет список транзакций в JSON-файл."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        data = [item.to_dict() for item in transactions]

        temp_path = self.file_path.with_suffix(".tmp")
        try:
            with temp_path.open("w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            temp_path.replace(self.file_path)
        finally:
            temp_path.unlink(missing_ok=True)
