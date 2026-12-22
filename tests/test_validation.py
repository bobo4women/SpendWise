import pytest

from app.services import TransactionService
from app.storage import JSONStorage


@pytest.mark.parametrize("amount", [0, -100, float("nan"), float("inf")])
def test_invalid_amount(tmp_path, amount):
    service = TransactionService(JSONStorage(tmp_path / "transactions.json"))

    with pytest.raises(ValueError):
        service.add_transaction("Test", amount, "Other", "expense")
