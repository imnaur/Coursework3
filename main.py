import json
from pathlib import Path

from src.class_db_manager import DBManager
from src.create_and_full_db import (
    create_db,
    create_tables,
    insert_companies_json,
    insert_vacancies_json,
)
from src.user import user_interface

data_hh = Path(__file__).parent / "data_hh"


def main():
    """Главная функция, собирает все функции в единую основную."""
    with open(data_hh / "vacancies.json", "r", encoding="utf-8") as f:
        vacancies_data = json.load(f)

    with open(data_hh / "companies.json", "r", encoding="utf-8") as f:
        companies_data = json.load(f)

    # Создаем базу данных
    create_db()
    create_tables()

    # Заполняем таблицы
    insert_companies_json(companies_data)
    insert_vacancies_json(vacancies_data)

    # Работаем с классом DBManager

    db = DBManager()

    # Взаимодействие с юзером
    user_interface(db)

    db.close()


if __name__ == "__main__":
    main()
