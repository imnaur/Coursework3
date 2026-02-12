from src.class_db_manager import DBManager


def user_interface(db: DBManager) -> None:
    """Функция для взаимодействия с пользователем."""
    db = DBManager()
    print("\nПривет! Это база данных hh_db c компаниями и их вакансиями.\n")

    while True:
        print("Выберите действия:")
        print("1 - Компании и количество вакансий")
        print("2 - Все вакансии")
        print("3 - Средняя зарплата")
        print("4 - Вакансии с зарплатой выше средней")
        print("5 - Поиск вакансий по ключевому слову")
        print("0 - Выход")

        choice = input("Введите номер команды: ")

        if choice == "1":
            for company, count in db.get_companies_and_vacancies_count():
                print(f"{company}: {count} вакансий")
        elif choice == "2":
            for company, vacancy, salary_from, salary_to, url in db.get_all_vacancies():
                print(f"{vacancy} ({company}) — зарплата от {salary_from} до {salary_to}, ссылка: {url}")
        elif choice == "3":
            avg_salary = db.get_avg_salary()
            if avg_salary is not None:
                print(f"Средняя зарплата по всем вакансиям: {avg_salary:.2f}")
            else:
                print("Нет данных для расчёта средней зарплаты.")
        elif choice == "4":
            for company, vacancy, salary_from, salary_to, url in db.get_vacancies_with_higher_salary():
                print(f"{vacancy} ({company}) — зарплата от {salary_from} до {salary_to}, ссылка: {url}")
        elif choice == "5":
            keyword = input("Введите ключевое слово для поиска вакансий: ")
            for company, vacancy, salary_from, salary_to, url in db.get_vacancies_with_keyword(keyword):
                print(f"{vacancy} ({company}) — зарплата от {salary_from} до {salary_to}, ссылка: {url}")
        elif choice == "0":
            print("Выход из программы")
            break
        else:
            print("Неверная команда, попробуйте снова")
