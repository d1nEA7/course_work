import datetime
import json
import logging
import os
import time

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
        logging.error("API_KEY для валют не найден в .env")
        return []

    result = []
    for currency in currencies:
        try:
            url = f"https://v6.exchangerate-api.com/v6/{api_key}/latest/{currency}"
            response = requests.get(url, timeout=10)

            if response.status_code != 200:
                logging.error(f"Ошибка HTTP {response.status_code} для {currency}")
                continue

            data = response.json()

            if data.get("result") != "success":
                logging.error(f"Ошибка API для {currency}: {data.get('error-type', 'unknown')}")
                continue

            rates = data.get("conversion_rates", {})
            rub_rate = rates.get("RUB")

            if rub_rate is None:
                logging.warning(f"Курс RUB не найден для {currency}")
                continue

            result.append({"currency": currency, "rate": round(float(rub_rate), 2)})

        except requests.exceptions.Timeout:
            logging.error(f"Таймаут для {currency}")
            continue
        except requests.exceptions.ConnectionError:
            logging.error(f"Ошибка соединения для {currency}")
            continue
        except Exception as e:
            logging.error(f"Ошибка для {currency}: {e}")
            continue

    return result


def get_stock_prise(list_stocks: list) -> list:
    """Получает текущие цены акций через Finnhub API."""
    if not list_stocks:
        return []

    api_key = os.getenv("API_KEY_2")
    if not api_key:
        logging.error("API_KEY_2 не найден в .env")
        return []

    try:
        finnhub_client = finnhub.Client(api_key=api_key)
    except Exception as e:
        logging.error(f"Ошибка инициализации Finnhub: {e}")
        return []

    result = []
    for stock in list_stocks:
        try:
            quote = finnhub_client.quote(stock)

            if not quote or "c" not in quote:
                logging.warning(f"Нет данных для {stock}")
                continue

            price = quote.get("c")
            if price is None or price == 0:
                logging.warning(f"Цена для {stock} отсутствует")
                continue

            result.append({"stock": stock, "price": round(price, 2)})

        except Exception as e:
            logging.error(f"Ошибка для {stock}: {e}")
            continue

    return result


def read_excel() -> pd.DataFrame:
    """Читает Excel-файл с транзакциями."""
    path = os.path.join(os.path.dirname(__file__), "..", "data", "operations.xlsx")
    operations_data = pd.read_excel(path)
    numeric_cols = operations_data.select_dtypes(include=['number']).columns
    operations_data[numeric_cols] = operations_data[numeric_cols].fillna(0)
    data = operations_data.sort_values(by="Сумма операции")
    return data


def filter_transactions_by_date(df: pd.DataFrame, date_str: str) -> pd.DataFrame:
    """Фильтрует транзакции с начала месяца по указанную дату."""
    if df.empty:
        return df

    try:
        dt = datetime.datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
        start_of_month = datetime.datetime(dt.year, dt.month, 1)

        df_copy = df.copy()
        df_copy["Дата операции"] = pd.to_datetime(
            df_copy["Дата операции"],
            format="%d.%m.%Y %H:%M:%S"
        )

        mask = (df_copy["Дата операции"] >= start_of_month) & (df_copy["Дата операции"] <= dt)
        return df_copy.loc[mask].copy()

    except Exception as e:
        logging.error(f"Ошибка фильтрации: {e}")
        return df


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
        if pd.isna(card) or card == 0 or card == "0":
            continue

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
    """Возвращает топ-5 транзакций по модулю суммы."""
    if data.empty:
        return []

    required_cols = ["Дата платежа", "Сумма платежа", "Категория"]
    if not all(col in data.columns for col in required_cols):
        return []

    if "Описание" not in data.columns:
        data["Описание"] = ""

    data = data[["Дата платежа", "Сумма платежа", "Категория", "Описание"]]
    data["abs_amount"] = data["Сумма платежа"].abs()
    expenses_pd = data.sort_values(by="abs_amount", ascending=False).head(5)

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
    elif 18 <= hour <= 22:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


if __name__ == "__main__":
    data = read_excel()
    print(filtrations_cards(data))