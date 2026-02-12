from src.api import get_companies, get_vacancies
from src.class_db_manager import DBManager
from src.create_and_full_db import (
    create_db,
    create_tables,
    insert_companies_json,
    insert_vacancies_json,
)
from src.user import user_interface

company_ids = [2180, 49357, 127256, 1942336, 4716984, 2476133, 80, 3529, 6093775, 3345, 4181]


def main() -> None:
    """Главная функция, собирает все функции в единую основную."""
    # 1 Создаем базу данных
    create_db()
    create_tables()

    # 2 Заполняем таблицы
    companies_data = get_companies(company_ids)
    vacancies_data = get_vacancies(company_ids)

    # 3. Заполняем таблицы
    insert_companies_json(companies_data)
    insert_vacancies_json(vacancies_data)

    # 4. Запускаем пользовательский интерфейс
    db = DBManager()
    user_interface(db)
    db.close()


if __name__ == "__main__":
    main()
