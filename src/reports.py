import json
import os
from datetime import datetime
from functools import wraps

import pandas as pd
from dateutil.relativedelta import relativedelta

from src.utils import read_excel


def decorator_write_result(file_name=None):
    """Сохраняет результат функции в JSON-файл."""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            result = result.fillna("")

            # Преобразуем все колонки с Timestamp в строки
            for col in result.columns:
                if pd.api.types.is_datetime64_any_dtype(result[col]):
                    result[col] = result[col].dt.strftime("%d.%m.%Y %H:%M:%S")

            result_json = result.to_dict(orient="records")

            report_name = file_name if file_name else "report.json"
            report_file = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                report_name
            )

            with open(report_file, "w", encoding="utf-8") as file:
                json.dump(result_json, file, ensure_ascii=False, indent=4)

            return result

        return wrapper

    return decorator


@decorator_write_result()
def spending_by_category(transactions, category, date=None):
    """Возвращает транзакции по категории за последние 3 месяца."""

    if not date:
        date = datetime.now().strftime("%d.%m.%Y")

    date_obj = datetime.strptime(date, "%d.%m.%Y")
    first_day = date_obj - relativedelta(months=3)

    df = transactions.copy()
    df["Дата платежа"] = pd.to_datetime(
        df["Дата платежа"],
        format="%d.%m.%Y",
        errors="coerce"
    )

    df = df.dropna(subset=["Дата платежа"])

    result = df[
        (df["Дата платежа"] >= first_day) &
        (df["Дата платежа"] <= date_obj) &
        (df["Категория"] == category)
        ]

    return result


if __name__ == "__main__":
    data = read_excel()
    result = spending_by_category(data, "Супермаркеты", "29.12.2021")
    print(result)