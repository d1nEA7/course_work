from src.reports import spending_by_category
from src.services import top_cashback
from src.utils import read_excel
from src.views import generator_json

data = read_excel()
print("Демонстрация веб отчетов")
print(generator_json(data, "2021-12-31 16:44:00"))
print("Демонстрация сервисов")
print(top_cashback(data, 2021, 3))
print("Демонстрация отчетов")
print(spending_by_category(data, "Супермаркеты", "21.07.2021"))