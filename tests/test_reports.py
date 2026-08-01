import pandas as pd
import pytest

from src.reports import spending_by_category


@pytest.fixture
def sample_data() -> pd.DataFrame:
    """Фикстура с тестовыми данными."""
    return pd.DataFrame([{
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
        "Сумма операции с округлением": 1620.27
    }])


def test_spending_by_category(sample_data: pd.DataFrame):
    """Тест: фильтрация по категории и дате."""
    result = spending_by_category(sample_data, "Супермаркеты", "19.11.2021")

    assert not result.empty
    assert len(result) == 1

    row = result.iloc[0]
    assert row["Категория"] == "Супермаркеты"
    assert row["Сумма платежа"] == -1620.27
    assert row["Номер карты"] == "*4556"


def test_spending_by_category_no_data(sample_data: pd.DataFrame):
    """Тест: категория, которой нет в данных."""
    result = spending_by_category(sample_data, "Несуществующая", "19.11.2021")
    assert result.empty


def test_spending_by_category_wrong_date(sample_data: pd.DataFrame):
    """Тест: дата вне диапазона."""
    result = spending_by_category(sample_data, "Супермаркеты", "01.01.2020")
    assert result.empty


def test_spending_by_category_no_date(sample_data: pd.DataFrame):
    """Тест: без указания даты."""
    result = spending_by_category(sample_data, "Супермаркеты")
    # Проверяем, что функция отработала без ошибок
    assert isinstance(result, pd.DataFrame)


def test_spending_by_category_multiple_transactions():
    """Тест: несколько транзакций по категории."""
    data = pd.DataFrame({
        "Дата платежа": ["01.12.2021", "15.12.2021", "20.12.2021"],
        "Категория": ["Супермаркеты", "Супермаркеты", "ЖКХ"],
        "Сумма платежа": [-100, -200, -1000]
    })

    result = spending_by_category(data, "Супермаркеты", "20.12.2021")

    assert len(result) == 2
    assert result["Сумма платежа"].sum() == -300


def test_spending_by_category_with_date_range():
    """Тест: проверка диапазона дат (последние 3 месяца)."""
    data = pd.DataFrame({
        "Дата платежа": ["01.10.2021", "01.11.2021", "01.12.2021", "01.01.2022"],
        "Категория": ["Супермаркеты", "Супермаркеты", "Супермаркеты", "Супермаркеты"],
        "Сумма платежа": [-100, -200, -300, -400]
    })

    # Должны попасть только за последние 3 месяца (октябрь, ноябрь, декабрь)
    result = spending_by_category(data, "Супермаркеты", "31.12.2021")

    assert len(result) == 3
    assert result["Сумма платежа"].sum() == -600