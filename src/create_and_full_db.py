import configparser
from typing import Dict, List, Optional

import psycopg2
from psycopg2.extensions import connection as _connection
from psycopg2.extensions import cursor as _cursor


def create_db() -> None:
    """Создание базы данных."""
    config = configparser.ConfigParser()
    config.read("config.ini")
    db = config["postgres"]
    conn: Optional[_connection] = None
    cursor: Optional[_cursor] = None

    try:

        conn = psycopg2.connect(
            host=db["host"],
            port=db["port"],
            database=db["database"],
            user=db["user"],
            password=db["password"],
        )
        conn.autocommit = True
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (db["database"],))
        if not cursor.fetchone():
            cursor.execute(f"CREATE DATABASE {db['database']};")
            print(f"База {db['database']} создана")
        else:
            print(f"База {db['database']} уже существует.")
    except Exception as e:
        print(f"Ошибка при создании БД: {e}")

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def create_tables() -> None:
    """Создание таблиц."""
    config = configparser.ConfigParser()
    config.read("config.ini")
    db = config["postgres"]

    conn: Optional[_connection] = None
    cursor: Optional[_cursor] = None

    try:
        conn = psycopg2.connect(
            host=db["host"],
            port=db["port"],
            database=db["database"],
            user=db["user"],
            password=db["password"],
        )
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS companies (
                company_id INTEGER PRIMARY KEY,
                company_name VARCHAR NOT NULL,
                area TEXT
            );
        """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS vacancies (
                vacancy_id INTEGER PRIMARY KEY,
                vacancy_name TEXT NOT NULL,
                salary_from INTEGER,
                salary_to INTEGER,
                vacancy_url TEXT,
                employer_id INTEGER REFERENCES companies(company_id)
            );
        """
        )

        conn.commit()
        print("Таблицы успешно созданы.")

    except Exception as e:
        print(f"Ошибка при создании таблиц: {e}")
        if conn:
            conn.rollback()

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# Заполнение таблиц данными


def insert_companies_json(companies: List[Dict]) -> None:
    """Заполнение таблицы companies."""
    config = configparser.ConfigParser()
    config.read("config.ini")
    db = config["postgres"]

    conn: Optional[_connection] = None
    cursor: Optional[_cursor] = None

    try:
        conn = psycopg2.connect(
            host=db["host"],
            port=db["port"],
            database=db["database"],
            user=db["user"],
            password=db["password"],
        )
        cursor = conn.cursor()

        for company in companies:
            cursor.execute(
                """
                INSERT INTO companies (company_id, company_name, area)
                VALUES (%s, %s, %s)
                ON CONFLICT (company_id) DO NOTHING;
            """,
                (
                    int(company["company_id"]),
                    company["company_name"],
                    company["area"],
                ),
            )

        conn.commit()

    except Exception as e:
        print(f"Ошибка при вставке компаний: {e}")
        if conn:
            conn.rollback()

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def insert_vacancies_json(vacancies: List[Dict]) -> None:
    """Заполнение таблицы vacancies."""
    config = configparser.ConfigParser()
    config.read("config.ini")
    db = config["postgres"]

    conn = None
    cursor = None

    try:
        conn = psycopg2.connect(
            host=db["host"],
            port=db["port"],
            database=db["database"],
            user=db["user"],
            password=db["password"],
        )
        cursor = conn.cursor()

        for vacancy in vacancies:
            salary_from = int(vacancy["salary_from"]) if vacancy.get("salary_from") else None
            salary_to = int(vacancy["salary_to"]) if vacancy.get("salary_to") else None

            cursor.execute(
                """
                INSERT INTO vacancies (
                    vacancy_id, vacancy_name, employer_id,
                    salary_from, salary_to, vacancy_url
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (vacancy_id) DO NOTHING;
            """,
                (
                    int(vacancy["vacancy_id"]),
                    vacancy["vacancy_name"],
                    int(vacancy["employer_id"]),
                    salary_from,
                    salary_to,
                    vacancy.get("vacancy_url"),
                ),
            )

        conn.commit()

    except Exception as e:
        print(f"Ошибка при вставке вакансий: {e}")
        if conn:
            conn.rollback()

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
