import configparser
import psycopg2

def create_db():
    """Создание базы данных."""
    config = configparser.ConfigParser()
    config.read("config.ini")
    db = config["postgres"]

    conn = psycopg2.connect(
        host=db["host"],
        port=db["port"],
        database=db["database"],
        user=db["user"],
        password=db["password"],
)
    conn.autocommit = True
    cursor = conn.cursor()
    cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{db['database']}';")
    if not cursor.fetchone():
        try:
            cursor.execute(f"CREATE DATABASE {db['database']};")
            print(f"База {db['database']} создана")
        except psycopg2.errors.DuplicateDatabase:
            print("База уже существует!")
    else:
        print(f"База {db['database']} уже существует.")
    cursor.close()
    conn.close()

def create_tables():
    """Создание таблиц для компаний и вакансий в базе данных."""
    config = configparser.ConfigParser()
    config.read("config.ini")
    db = config["postgres"]

    conn = psycopg2.connect(
        host=db["host"],
        port=db["port"],
        database=db["database"],
        user=db["user"],
        password=db["password"],
    )
    cursor = conn.cursor()
#Создаем таблицу компаний
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS companies (
        company_id INTEGER PRIMARY KEY,
        company_name VARCHAR NOT NULL,
        area TEXT);
    """)
# Создаем таблицу вакансий
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vacancies (
        vacancy_id INTEGER PRIMARY KEY,
        vacancy_name TEXT NOT NULL,
        salary_from INTEGER,
        salary_to INTEGER,
        vacancy_url TEXT,
        employer_id INTEGER REFERENCES companies(company_id)
    );
    """)
    conn.commit()
    cursor.close()
    conn.close()
    print("Таблицы companies и vacancies созданы.")



# Заполнение таблиц данными

def insert_companies_json(companies):
    """Внедрение JSON файла компаний в соответствующую таблицу."""
    config = configparser.ConfigParser()
    config.read("config.ini")
    db = config["postgres"]
    conn = psycopg2.connect(
        host=db["host"],
        port=db["port"],
        database=db["database"],
        user=db["user"],
        password=db["password"]
    )
    cursor = conn.cursor()
    for company in companies:
        cursor.execute(
            """
            INSERT INTO companies (company_id, company_name, area)
            VALUES (%s, %s, %s)
            ON CONFLICT (company_id) DO NOTHING""",
            (
                int(company["company_id"]),
                company["company_name"],
                company["area"]
            )
        )
    conn.commit()
    cursor.close()
    conn.close()


def insert_vacancies_json(vacancies):
    """Внедрение JSON файла вакансий в соответствующую таблицу."""
    config = configparser.ConfigParser()
    config.read("config.ini")
    db = config["postgres"]
    conn = psycopg2.connect(
        host=db["host"],
        port=db["port"],
        database=db["database"],
        user=db["user"],
        password=db["password"],
    )
    cursor = conn.cursor()

    for vacancy in vacancies:
        # Проверяем salary_from и salary_to, чтобы не было None -> int
        salary_from = int(vacancy["salary_from"]) if vacancy.get("salary_from") is not None else None
        salary_to = int(vacancy["salary_to"]) if vacancy.get("salary_to") is not None else None

        cursor.execute(
            """
            INSERT INTO vacancies (
                vacancy_id, vacancy_name, employer_id, salary_from, salary_to, vacancy_url
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (vacancy_id) DO NOTHING
            """,
            (
                int(vacancy["vacancy_id"]),
                vacancy["vacancy_name"],
                int(vacancy["employer_id"]),
                salary_from,
                salary_to,
                vacancy.get("vacancy_url")
            )
        )

    conn.commit()
    cursor.close()
    conn.close()