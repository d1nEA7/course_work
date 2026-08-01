import json

import pandas as pd
import pytest

from src.services import top_cashback


def test_top_cashback(sample_data_multiple: pd.DataFrame):
    """Тест: топ-3 категории по кешбэку."""
    result = top_cashback(sample_data_multiple, 2021, 12)
    result_dict = json.loads(result)

    assert isinstance(result_dict, dict)
    assert len(result_dict) == 3

    # Супермаркеты: 100 + 200 = 300 / 100 = 3
    assert result_dict["Супермаркеты"] == 3
    # ЖКХ: 1000 / 100 = 10
    assert result_dict["ЖКХ"] == 10


def test_top_cashback_no_data():
    """Тест: пустые данные."""
    empty_df = pd.DataFrame()
    result = top_cashback(empty_df, 2021, 12)
    result_dict = json.loads(result)
    assert result_dict == {}


def test_top_cashback_wrong_month(sample_data_multiple: pd.DataFrame):
    """Тест: месяц без данных."""
    result = top_cashback(sample_data_multiple, 2020, 1)
    result_dict = json.loads(result)
    assert result_dict == {}


def test_top_cashback_no_expenses():
    """Тест: только доходы (без расходов)."""
    data = pd.DataFrame({
        "Дата платежа": ["01.12.2021"],
        "Категория": ["Супермаркеты"],
        "Сумма платежа": [100]  # положительная сумма (доход)
    })
    result = top_cashback(data, 2021, 12)
    result_dict = json.loads(result)
    assert result_dict == {}