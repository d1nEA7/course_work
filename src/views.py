import pandas as pd
from datetime import datetime

from src.utils import reading_excel


def json_finish(date_end, date_start=None):
    date_end = datetime.strptime(date_end, '%d-%m-%Y')
    date_start = datetime(1, date_end.month, date_end.year)
    data = reading_excel()
    data["Дата платежа"] = pd.to_datetime(data["Дата платежа"], dayfirst=True)
    data_range_date = data.loc[date_start <= data["Дата платежа"]].loc[data["Дата платежа"] <= date_end]
    return

if __name__ == '__main__':
    json_finish("2026-05-05")

    