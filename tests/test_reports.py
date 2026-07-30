import pandas as pd
import pytest

from src.reports import spending_by_category


# , "Супермаркеты", "19.11.2021"
def test_spending_by_category(sample_data: pd.DataFrame):
    assert spending_by_category(sample_data, "Супермаркеты", "19.11.2021").equals(sample_data)
