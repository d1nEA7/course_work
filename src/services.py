import datetime
import json
from calendar import monthrange

import pandas as pd

from src.utils import reading_excel


def top_cashback(data, year, month):
    """Возвращает топ-3 категории с наибольшим кешбэком за месяц."""

    if data.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    # Удаляем строки с пустыми датами
    data = data.dropna(subset=["Дата платежа"])

    if data.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    first_day = pd.Timestamp(datetime.date(year, month, 1))
    last_day = pd.Timestamp(datetime.date(year, month, monthrange(year, month)[1]))

    data_sort = data[["Дата платежа", "Сумма платежа", "Категория"]]

    # Фильтруем по дате
    data_filter = data_sort[
        (
                (pd.to_datetime(data_sort["Дата платежа"], format="%d.%m.%Y") >= first_day) &
                (pd.to_datetime(data_sort["Дата платежа"], format="%d.%m.%Y") <= last_day)
        )
    ]

    if data_filter.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    # ✅ БЕРЁМ ТОЛЬКО РАСХОДЫ (отрицательные суммы)
    data_filter = data_filter[data_filter["Сумма платежа"] < 0]

    if data_filter.empty:
        return json.dumps({}, indent=4, ensure_ascii=False)

    group_expenses_pd = round(data_filter.groupby("Категория")["Сумма платежа"].sum().abs(), 2).reset_index()
    expenses_pd = group_expenses_pd.sort_values(by="Сумма платежа", ascending=False).head(3)

    result = {}
    for _, row in expenses_pd.iterrows():
        result[row["Категория"]] = int(round(row["Сумма платежа"] / 100, 0))

    return json.dumps(result, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    data = reading_excel()
    print(top_cashback(data, 2021, 3))