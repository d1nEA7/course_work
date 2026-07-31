import datetime
import json
from calendar import monthrange

import pandas as pd

from src.utils import read_excel


def top_cashback(data, year, month):
    """Возвращает топ-3 категории с наибольшим кешбэком за месяц."""

    if data.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    # Проверяем наличие колонки
    if "Дата платежа" not in data.columns:
        return json.dumps({}, indent=4, ensure_ascii=False)

    # Создаём копию данных
    df = data.copy()

    # 1. Удаляем пустые строки
    df = df.dropna(subset=["Дата платежа"])

    # 2. Удаляем строки, где дата = "0" или 0 (число)
    df = df[df["Дата платежа"] != "0"]
    df = df[df["Дата платежа"] != 0]
    df = df[df["Дата платежа"].astype(str).str.strip() != ""]

    # 3. Преобразуем даты и удаляем невалидные
    df["Дата платежа"] = pd.to_datetime(
        df["Дата платежа"],
        format="%d.%m.%Y",
        errors="coerce"
    )

    # 4. Удаляем строки, где дата невалидна (NaT)
    df = df.dropna(subset=["Дата платежа"])

    if df.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    # Фильтруем по году и месяцу
    first_day = pd.Timestamp(datetime.date(year, month, 1))
    last_day = pd.Timestamp(datetime.date(year, month, monthrange(year, month)[1]))

    df = df[(df["Дата платежа"] >= first_day) & (df["Дата платежа"] <= last_day)]

    if df.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)


    df = df[df["Сумма платежа"] < 0]

    if df.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    # Группируем по категориям
    group_expenses = round(df.groupby("Категория")["Сумма платежа"].sum().abs(), 2).reset_index()
    top_expenses = group_expenses.sort_values(by="Сумма платежа", ascending=False).head(3)

    result = {}
    for _, row in top_expenses.iterrows():
        result[row["Категория"]] = int(round(row["Сумма платежа"] / 100, 0))

    return json.dumps(result, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    data = read_excel()
    print(top_cashback(data, 2021, 3))