import datetime
import json
import os

import finnhub
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()


def get_currency_rates(currencies: list) -> list:
    """Получает курсы валют."""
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

            rates = data.get("conversion_rates").get("RUB")
            # result[currency] = rates
            result.append({"currency": currency, "rates": round(float(rates), 2)})
        return result
    except Exception as e:

        return [{}]


def get_stock_prise(list_stocks: list) -> list:
    """получение стоимости акций"""
    finnhub_client = finnhub.Client(api_key=os.getenv("API_KEY_2"))
    result = []
    for stock in list_stocks:
        quote = finnhub_client.quote(stock)
        result.append({"stock": stock, "price": quote.get("c")})
    return result


# operations_data = pd.read_excel("data/operations.xlsx")
def reading_excel():
    """читает файл Excel"""
    path = os.path.join(os.path.dirname(__file__), "..", "data", "operations.xlsx")
    operations_data = pd.read_excel(path)
    operations_data.fillna(0)
    data = operations_data.sort_values(by="Сумма операции")
    return data


def filtrations_cards(data):
    """группирует по номеру карты и возвращает словарь"""

    expenses_pd = data[data["Сумма операции"] < 0]
    group_expenses_pd = round(expenses_pd.groupby("Номер карты")["Сумма операции"].sum().abs(), 2)
    result = []
    for card, expenses in group_expenses_pd.items():
        cashback = round(expenses / 100, 2)
        # card.replace("*", "")
        result.append({"last_digits": card.replace("*", ""), "total_spent": expenses, "cashback": cashback})
    return result


def top_transactions(data):
    """"""
    data = data[["Дата платежа", "Сумма платежа", "Категория", "Описание"]]
    expenses_pd = data.sort_values(by="Сумма платежа", ascending=False).head(5)
    result = []
    for index, row in expenses_pd.iterrows():
        result.append(
            {
                "date": row["Дата платежа"],
                "amount": row["Сумма платежа"],
                "category": row["Категория"],
                "description": row["Описание"],
            }
        )
    return result


def greeting() -> str:
    """приветствие по времени суток"""
    date_obj = datetime.datetime.now()
    hour = date_obj.hour
    if 6 <= hour <= 11:
        return "Доброе утро"
    elif 12 <= hour <= 17:
        return "Добрый день"
    elif 18 <= hour <= 23:
        return "Добрый вечер"
    elif 0 <= hour <= 5:
        return "Доброй ночи"


# def info_card(data_cards:dict) -> dict:
#     for card in data_cards:


if __name__ == "__main__":
    # print(get_currency_rates(["USD", "EUR"]))

    # print(get_stock_prise(["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]))
    finnhub_client = finnhub.Client(api_key=os.getenv("API_KEY_2"))
    print(finnhub_client.quote("AAPL"))
