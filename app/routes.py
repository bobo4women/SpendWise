"""Маршруты веб-приложения SpendWise."""

from flask import (
    Blueprint,
    Response,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

from app.services import TransactionService
from app.strategies import OperationDispatcher

main_bp = Blueprint("main", __name__)


def get_service() -> TransactionService:
    """Возвращает сервис транзакций из настроек приложения."""
    return current_app.extensions["transaction_service"]


def get_dispatcher() -> OperationDispatcher:
    """Возвращает диспетчер операций из настроек приложения."""
    return current_app.extensions["operation_dispatcher"]


@main_bp.route("/")
def index() -> str:
    """Отображает главную страницу с финансовыми операциями."""
    service = get_service()

    return render_template(
        "index.html",
        error=request.args.get("error") == "1",
        transactions=service.get_sorted_transactions(),
        income=service.calculate_income(),
        expenses=service.calculate_expenses(),
        balance=service.calculate_balance(),
        categories=service.calculate_categories(),
    )


@main_bp.route("/add", methods=["POST"])
def add() -> Response:
    """Добавляет новую финансовую операцию."""
    try:
        title = request.form.get("title", "")
        amount = float(request.form.get("amount", "0"))
        category = request.form.get("category", "Другое")
        transaction_type = request.form.get("type", "expense")

        if transaction_type not in {"income", "expense"}:
            raise ValueError("Неизвестный тип операции")

        get_dispatcher().dispatch(
            f"add_{transaction_type}",
            title=title,
            amount=amount,
            category=category,
        )

    except (ValueError, TypeError):
        current_app.logger.warning("Некорректные данные транзакции")
        return redirect(url_for("main.index", error=1))

    return redirect(url_for("main.index"))


@main_bp.route("/delete/<int:transaction_id>")
def delete(transaction_id: int) -> Response:
    """Удаляет транзакцию по её идентификатору."""
    get_dispatcher().dispatch(
        "delete",
        transaction_id=transaction_id,
    )
    return redirect(url_for("main.index"))


@main_bp.route("/statistics")
def statistics() -> str:
    """Отображает страницу финансовой статистики."""
    service = get_service()

    return render_template(
        "statistics.html",
        income=service.calculate_income(),
        expenses=service.calculate_expenses(),
        balance=service.calculate_balance(),
        categories=service.calculate_categories(),
    )


@main_bp.route("/about")
def about() -> str:
    """Возвращает информацию о приложении."""
    return """
    <h1>SpendWise</h1>
    <p>Приложение для учёта личных финансов.</p>
    <a href="/">На главную</a>
    """


@main_bp.route("/api/transactions")
def api_transactions() -> Response:
    """Возвращает список транзакций в формате JSON."""
    transactions = [item.to_dict() for item in get_service().get_sorted_transactions()]
    return jsonify(transactions)


@main_bp.route("/api/balance")
def api_balance() -> Response:
    """Возвращает общие суммы доходов, расходов и баланс."""
    service = get_service()

    return jsonify(
        {
            "income": service.calculate_income(),
            "expenses": service.calculate_expenses(),
            "balance": service.calculate_balance(),
        }
    )


@main_bp.route("/api/statistics")
def api_statistics() -> Response:
    """Возвращает финансовую статистику в формате JSON."""
    service = get_service()

    return jsonify(
        {
            "categories": service.calculate_categories(),
            "income": service.calculate_income(),
            "expenses": service.calculate_expenses(),
        }
    )
