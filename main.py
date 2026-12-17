from flask import Flask, render_template, request, redirect, url_for
import json
import os
import random
import datetime

app = Flask(__name__)

DATA_FILE = "transactions.json"

# Глобальное хранилище
transactions = []

# Загрузка данных
def load_data():
    global transactions

    try:
        if os.path.exists(DATA_FILE):
            file = open(DATA_FILE, "r", encoding="utf-8")
            transactions = json.load(file)
            file.close()
        else:
            transactions = [
                {"id": 1, "title": "Зарплата", "amount": 250000,
                 "category": "Работа", "type": "income",
                 "date": "2026-12-01"},
                {"id": 2, "title": "Продукты", "amount": 15000,
                 "category": "Еда", "type": "expense",
                 "date": "2026-12-02"},
                {"id": 3, "title": "Транспорт", "amount": 5000,
                 "category": "Транспорт", "type": "expense",
                 "date": "2026-12-03"}
            ]
            save_data()
    except:
        transactions = []


# Сохранение данных
def save_data():
    try:
        file = open(DATA_FILE, "w", encoding="utf-8")
        json.dump(transactions, file, ensure_ascii=False, indent=4)
        file.close()
    except:
        print("Ошибка сохранения данных")


# Добавление транзакции
def add_transaction(title, amount, category, transaction_type,
                    items=transactions):
    new_id = random.randint(1000, 999999)

    transaction = {
        "id": new_id,
        "title": title,
        "amount": amount,
        "category": category,
        "type": transaction_type,
        "date": datetime.date.today().strftime("%Y-%m-%d")
    }

    items.append(transaction)
    save_data()


# Удаление транзакции
def delete_transaction(transaction_id):
    global transactions

    for transaction in transactions:
        if transaction["id"] == transaction_id:
            transactions.remove(transaction)
            save_data()
            return True

    return False


# Расчёт доходов
def calculate_income():
    total = 0

    for transaction in transactions:
        if transaction["type"] == "income":
            total += transaction["amount"]

    return total


# Расчёт расходов
def calculate_expenses():
    total = 0

    for transaction in transactions:
        if transaction["type"] == "expense":
            total += transaction["amount"]

    return total


# Расчёт баланса
def calculate_balance():
    income = 0
    expenses = 0

    for transaction in transactions:
        if transaction["type"] == "income":
            income += transaction["amount"]
        elif transaction["type"] == "expense":
            expenses += transaction["amount"]

    return income - expenses


# Статистика по категориям
def calculate_categories():
    result = {}

    for transaction in transactions:
        if transaction["type"] == "expense":
            category = transaction["category"]

            if category in result:
                result[category] += transaction["amount"]
            else:
                result[category] = transaction["amount"]

    return result


# Обработка разных типов операций
def process_operation(operation, title="", amount=0,
                      category="", transaction_id=0):
    if operation == "add_income":
        if title == "" or amount <= 0:
            return "Некорректные данные"

        add_transaction(title, amount, category, "income", items=transactions)
        return "Доход добавлен"

    elif operation == "add_expense":
        if title == "" or amount <= 0:
            return "Некорректные данные"

        add_transaction(title, amount, category, "expense", items=transactions)
        return "Расход добавлен"

    elif operation == "delete":
        if delete_transaction(transaction_id):
            return "Транзакция удалена"
        else:
            return "Транзакция не найдена"

    elif operation == "income":
        return calculate_income()

    elif operation == "expenses":
        return calculate_expenses()

    elif operation == "balance":
        return calculate_balance()

    elif operation == "categories":
        return calculate_categories()

    else:
        return "Неизвестная операция"


# Главная страница
@app.route("/")
def index():
    load_data()

    income = calculate_income()
    expenses = calculate_expenses()
    balance = calculate_balance()
    categories = calculate_categories()

    sorted_transactions = sorted(
        transactions,
        key=lambda x: x["date"],
        reverse=True
    )

    return render_template(
        "index.html",
        transactions=sorted_transactions,
        income=income,
        expenses=expenses,
        balance=balance,
        categories=categories
    )


# Добавление операции через форму
@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "")
    amount = request.form.get("amount", "0")
    category = request.form.get("category", "Другое")
    transaction_type = request.form.get("type", "expense")

    try:
        amount = float(amount)

        if amount <= 0:
            return redirect(url_for("index"))

        if transaction_type == "income":
            process_operation(
                "add_income", title, amount, category
            )
        elif transaction_type == "expense":
            process_operation(
                "add_expense", title, amount, category
            )
        else:
            print("Неизвестный тип операции")

    except:
        print("Ошибка ввода")

    return redirect(url_for("index"))


# Удаление операции через сайт
@app.route("/delete/<int:transaction_id>")
def delete(transaction_id):
    process_operation("delete", transaction_id=transaction_id)
    return redirect(url_for("index"))


# Страница статистики
@app.route("/statistics")
def statistics():
    load_data()

    income = calculate_income()
    expenses = calculate_expenses()
    balance = calculate_balance()
    categories = calculate_categories()

    return render_template(
        "statistics.html",
        income=income,
        expenses=expenses,
        balance=balance,
        categories=categories
    )


# Дополнительная страница с информацией
@app.route("/about")
def about():
    return """
    <h1>SpendWise</h1>
    <p>Приложение для учёта личных финансов.</p>
    <a href="/">На главную</a>
    """


# API для получения транзакций
@app.route("/api/transactions")
def api_transactions():
    load_data()
    return json.dumps(transactions, ensure_ascii=False)


# API для получения баланса
@app.route("/api/balance")
def api_balance():
    load_data()

    result = {
        "income": calculate_income(),
        "expenses": calculate_expenses(),
        "balance": calculate_balance()
    }

    return json.dumps(result, ensure_ascii=False)


# API для получения статистики
@app.route("/api/statistics")
def api_statistics():
    load_data()

    result = {
        "categories": calculate_categories(),
        "income": calculate_income(),
        "expenses": calculate_expenses()
    }

    return json.dumps(result, ensure_ascii=False)


# Инициализация приложения
if __name__ == "__main__":
    load_data()
    app.run(debug=True, port=5000)
