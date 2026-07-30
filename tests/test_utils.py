from datetime import datetime
from unittest.mock import MagicMock, patch
from src.utils import filtrations_cards, top_transactions, greeting, reading_excel, get_currency_rates, get_stock_prise
import pandas as pd


def test_filtrations_cards(sample_data):
    assert filtrations_cards(sample_data) == [{"cashback": 16.2, "last_digits": "4556", "total_spent": 1620.27}]
    assert filtrations_cards(sample_data) == [{"last_digits": "4556", "total_spent": 1620.27, "cashback": 16.2}]


def test_top_transactions(sample_data):
    result = top_transactions(sample_data)
    assert result == [
        {"date": "19.11.2021", "amount": -1620.27, "category": "Супермаркеты", "description": "Перекрёсток"}
    ]


def test_greeting():

    with patch("datetime.datetime") as mock_date_time:
        mock_now = datetime(2021, 11, 19, 13, 45, 56)
        mock_date_time.now.return_value = mock_now
        assert greeting() == "Добрый день"
        mock_now = datetime(2021, 11, 19, 20, 45, 56)
        mock_date_time.now.return_value = mock_now
        assert greeting() == "Добрый вечер"
        mock_now = datetime(2021, 11, 19, 3, 45, 56)
        mock_date_time.now.return_value = mock_now
        assert greeting() == "Доброй ночи"
        mock_now = datetime(2021, 11, 19, 7, 45, 56)
        mock_date_time.now.return_value = mock_now
        assert greeting() == "Доброе утро"


@patch("src.utils.pd.read_excel")
def test_read_excel(mock_read_excel):
    sample_data = pd.DataFrame(
        [
            {
                "Дата операции": "19.11.2021 10:05:18",
                "Дата платежа": "19.11.2021",
                "Номер карты": "*4556",
                "Статус": "OK",
                "Сумма операции": -1620.27,
                "Валюта операции": "RUB",
                "Сумма платежа": -1620.27,
                "Валюта платежа": "RUB",
                "Кэшбэк": 81.0,
                "Категория": "Супермаркеты",
                "MCC": 5411.0,
                "Описание": "Перекрёсток",
                "Бонусы (включая кэшбэк)": 81,
                "Округление на инвесткопилку": 0,
                "Сумма операции с округлением": 1620.27,
            }
        ]
    )
    mock_read_excel.return_value = sample_data
    assert len(reading_excel()) == 1


def test_get_stock_prise():
    with patch("src.utils.finnhub") as mock_get:
        price = {"c": 100}
        mock_client = MagicMock()

        mock_client.quote.return_value = price
        mock_get.Client.return_value = mock_client
        result = get_stock_prise(["AAPL"])
        assert result == [{"stock": "AAPL", "price": 100}]


@patch("os.getenv")
@patch("requests.get")
def test_get_currency_rates(mock_url, mock_env):
    mock_env.return_value = "test"
    mock_url.return_value.json.return_value = {"result": "success", "conversion_rates": {"RUB": 100}}

    assert get_currency_rates(["testcurrency"]) == [{"currency": "testcurrency", "rates": 100.0}]
    mock_url.assert_called_once_with("https://v6.exchangerate-api.com/v6/test/latest/testcurrency", timeout=10)
    assert get_currency_rates([]) == []
