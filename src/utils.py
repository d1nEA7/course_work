import datetime
import json
import os

import finnhub
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()


def get_currency_rates(currencies: list) -> list:
    """Получает курсы валют к рублю через API."""
    if not currencies:
        return []

    api_key = os.getenv("API_KEY")
    if not api_key:
        return []

    try:
        result = []
        for currency in currencies:
            url = f"https://v6.exchangerate-api.com/v6/{api_key}/latest/{currency}"
            data = requests.get(url, timeout=10).json()

            if data.get("result") != "success":
                continue

            rates = data.get("conversion_rates", {}).get("RUB")
            if rates:
                result.append({"currency": currency, "rates": round(float(rates), 2)})
        return result
    except Exception:
        return []


def get_stock_prise(list_stocks: list) -> list:
    """Получает текущие цены акций через Finnhub API."""
    finnhub_client = finnhub.Client(api_key=os.getenv("API_KEY_2"))
    result = []
    for stock in list_stocks:
        quote = finnhub_client.quote(stock)
        price = quote.get("c")
        if price:
            result.append({"stock": stock, "price": price})
    return result


def read_excel() -> pd.DataFrame:
    """Читает Excel-файл с транзакциями."""
    path = os.path.join(os.path.dirname(__file__), "..", "data", "operations.xlsx")
    operations_data = pd.read_excel(path)
    operations_data = operations_data.fillna(0)
    data = operations_data.sort_values(by="Сумма операции")
    return data


def reading_excel() -> pd.DataFrame:
    """Алиас для read_excel (для обратной совместимости)."""
    return read_excel()


def filtrations_cards(data: pd.DataFrame) -> list:
    """Группирует расходы по картам и возвращает данные с кешбэком."""
    if data.empty:
        return []

    expenses_pd = data[data["Сумма операции"] < 0]
    if expenses_pd.empty:
        return []

    group_expenses_pd = round(expenses_pd.groupby("Номер карты")["Сумма операции"].sum().abs(), 2)

    result = []
    for card, expenses in group_expenses_pd.items():
        cashback = round(expenses / 100, 2)
        card_str = str(card)
        last_digits = card_str.replace("*", "").strip()

        result.append({
            "last_digits": last_digits,
            "total_spent": expenses,
            "cashback": cashback
        })
    return result


def top_transactions(data: pd.DataFrame) -> list:
    """Возвращает топ-5 транзакций по сумме платежа."""
    if data.empty:
        return []

    required_cols = ["Дата платежа", "Сумма платежа", "Категория"]
    if not all(col in data.columns for col in required_cols):
        return []

    if "Описание" not in data.columns:
        data["Описание"] = ""

    data = data[["Дата платежа", "Сумма платежа", "Категория", "Описание"]]
    expenses_pd = data.sort_values(by="Сумма платежа", ascending=False).head(5)

    result = []
    for _, row in expenses_pd.iterrows():
        result.append({
            "date": row["Дата платежа"],
            "amount": row["Сумма платежа"],
            "category": row["Категория"],
            "description": row["Описание"],
        })
    return result


def greeting() -> str:
    """Возвращает приветствие по текущему времени суток."""
    now = datetime.datetime.now()
    hour = now.hour

    if 6 <= hour <= 11:
        return "Доброе утро"
    elif 12 <= hour <= 17:
        return "Добрый день"
    elif 18 <= hour <= 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


if __name__ == "__main__":
    data = reading_excel()
    print(filtrations_cards(data))