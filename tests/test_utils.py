import pandas as pd
import pytest
from src.utils import (
    filtrations_cards,
    get_currency_rates,
    get_stock_prise,
    greeting,
    top_transactions
)


def test_filtrations_cards(sample_data_cards: pd.DataFrame):
    """Тест: группировка по картам."""
    result = filtrations_cards(sample_data_cards)

    assert len(result) == 2

    card_7197 = next(c for c in result if c["last_digits"] == "7197")
    assert card_7197["total_spent"] == 300.0
    assert card_7197["cashback"] == 3.0

    card_5091 = next(c for c in result if c["last_digits"] == "5091")
    assert card_5091["total_spent"] == 50.0
    assert card_5091["cashback"] == 0.5


def test_filtrations_cards_empty():
    """Тест: пустые данные."""
    empty_df = pd.DataFrame()
    result = filtrations_cards(empty_df)
    assert result == []


def test_top_transactions(sample_data_multiple: pd.DataFrame):
    """Тест: топ-5 транзакций."""
    # Добавляем колонку "Описание" для теста
    sample_data_multiple["Описание"] = ["Магнит", "Перекрёсток", "Квартплата", "Метро"]
    result = top_transactions(sample_data_multiple)
    assert len(result) == 4


def test_top_transactions_empty():
    """Тест: пустые данные для топ-транзакций."""
    empty_df = pd.DataFrame()
    result = top_transactions(empty_df)
    assert result == []


def test_greeting():
    """Тест: приветствие."""
    result = greeting()
    assert isinstance(result, str)


def test_get_currency_rates():
    """Тест: получение курсов валют."""
    result = get_currency_rates(["USD", "EUR"])
    assert isinstance(result, list)


def test_get_currency_rates_empty():
    """Тест: пустой список валют."""
    result = get_currency_rates([])
    assert result == []


def test_get_stock_prise():
    """Тест: получение цен акций."""
    result = get_stock_prise(["AAPL"])
    assert isinstance(result, list)