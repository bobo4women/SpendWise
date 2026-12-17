"""Модели данных приложения SpendWise."""

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class Transaction:
    """Представляет одну финансовую транзакцию."""

    id: int
    title: str
    amount: float
    category: str
    type: str
    date: str

    def to_dict(self) -> dict[str, Any]:
        """Преобразует транзакцию в словарь."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Transaction":
        """Создаёт транзакцию из словаря."""
        return cls(
            id=int(data["id"]),
            title=str(data["title"]),
            amount=float(data["amount"]),
            category=str(data["category"]),
            type=str(data["type"]),
            date=str(data["date"]),
        )
