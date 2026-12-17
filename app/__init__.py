"""Инициализация Flask-приложения SpendWise."""

from pathlib import Path

from flask import Flask

from app.routes import main_bp
from app.services import TransactionService
from app.storage import JSONStorage
from app.strategies import OperationDispatcher


def create_app() -> Flask:
    """Создаёт приложение и настраивает его компоненты."""
    project_root = Path(__file__).resolve().parent.parent

    app = Flask(
        __name__,
        template_folder=str(project_root / "templates"),
        static_folder=str(project_root / "static"),
    )

    data_file = project_root / "transactions.json"

    storage = JSONStorage(data_file)
    service = TransactionService(storage)

    app.extensions["transaction_service"] = service
    app.extensions["operation_dispatcher"] = OperationDispatcher(service)

    app.register_blueprint(main_bp)

    return app
