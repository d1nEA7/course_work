import json
import os

from src.utils import (
    filtrations_cards,
    get_currency_rates,
    get_stock_prise,
    greeting,
    read_excel,
    top_transactions, read_excel
)


def read_user_json():
    """Читает файл с настройками пользователя."""
    settings = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data/user_settings.json")
    with open(settings) as json_file:
        data_user = json.load(json_file)
    return data_user


def generator_json(data, date_str: str = None):
    """Генерирует JSON-ответ для главной страницы."""
    result = {}

    result["greeting"] = greeting()
    result["cards"] = filtrations_cards(data)
    result["top_transactions"] = top_transactions(data)

    data_user = read_user_json()
    result["currency_rates"] = get_currency_rates(data_user["user_currencies"])
    result["stock_prise"] = get_stock_prise(data_user["user_stocks"])

    return json.dumps(result, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    data = read_excel()
    print(generator_json(data))