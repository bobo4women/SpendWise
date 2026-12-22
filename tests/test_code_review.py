from unittest.mock import patch

import pytest

from app import create_app
from app.services import TransactionService
from app.storage import JSONStorage


def test_failed_save(tmp_path):
    storage = JSONStorage(tmp_path / "data.json")
    service = TransactionService(storage)
    before = service.transactions.copy()

    with patch.object(storage, "save", side_effect=OSError):
        with pytest.raises(OSError):
            service.add_transaction("Test", 100, "Other", "expense")

    assert service.transactions == before


def test_atomic_storage(tmp_path):
    storage = JSONStorage(tmp_path / "data.json")
    transactions = storage.load()
    before = storage.file_path.read_bytes()

    with patch("app.storage.json.dump", side_effect=OSError):
        with pytest.raises(OSError):
            storage.save(transactions)

    assert storage.file_path.read_bytes() == before
    assert not storage.file_path.with_suffix(".tmp").exists()


def test_error_message():
    client = create_app().test_client()
    response = client.post(
        "/add",
        data={"title": "Test", "amount": "-100"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b'role="alert"' in response.data
