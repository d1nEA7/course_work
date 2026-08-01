import datetime
import json
from calendar import monthrange

import pandas as pd

from src.utils import read_excel


def top_cashback(data, year, month):
    """Возвращает топ-7 категорий с кешбэком, выделяя Переводы и Наличные."""

    if data.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    if "Дата платежа" not in data.columns:
        return json.dumps({}, indent=4, ensure_ascii=False)

    df = data.copy()
    df = df.dropna(subset=["Дата платежа"])
    df = df[df["Дата платежа"] != "0"]
    df = df[df["Дата платежа"] != 0]
    df = df[df["Дата платежа"].astype(str).str.strip() != ""]

    df["Дата платежа"] = pd.to_datetime(
        df["Дата платежа"],
        format="%d.%m.%Y",
        errors="coerce"
    )
    df = df.dropna(subset=["Дата платежа"])

    if df.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    first_day = pd.Timestamp(datetime.date(year, month, 1))
    last_day = pd.Timestamp(datetime.date(year, month, monthrange(year, month)[1]))

    df = df[(df["Дата платежа"] >= first_day) & (df["Дата платежа"] <= last_day)]

    if df.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    df = df[df["Сумма платежа"] < 0]

    if df.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    group_expenses = round(df.groupby("Категория")["Сумма платежа"].sum().abs(), 2).reset_index()

    # Выделяем Переводы и Наличные
    transfers = group_expenses[group_expenses["Категория"] == "Переводы"]
    cash = group_expenses[group_expenses["Категория"] == "Наличные"]

    transfer_sum = transfers["Сумма платежа"].sum() if not transfers.empty else 0
    cash_sum = cash["Сумма платежа"].sum() if not cash.empty else 0

    # Остальные категории (без Переводов и Наличных)
    other_categories = group_expenses[
        ~group_expenses["Категория"].isin(["Переводы", "Наличные"])
    ]

    # Топ-7 остальных категорий
    other_categories = other_categories.sort_values(by="Сумма платежа", ascending=False)
    top7 = other_categories.head(7)

    # Остальные → "Остальное"
    others_sum = other_categories.iloc[7:]["Сумма платежа"].sum()

    # Формируем результат
    result = {}

    if transfer_sum > 0:
        result["Переводы"] = int(round(transfer_sum / 100, 0))
    if cash_sum > 0:
        result["Наличные"] = int(round(cash_sum / 100, 0))

    for _, row in top7.iterrows():
        result[row["Категория"]] = int(round(row["Сумма платежа"] / 100, 0))

    if others_sum > 0:
        result["Остальное"] = int(round(others_sum / 100, 0))

    return json.dumps(result, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    data = read_excel()
    print(top_cashback(data, 2021, 3))