import configparser
from typing import List, Optional, Tuple

import psycopg2


class DBManager:
    """Класс для работы с базой данных вакансий."""

    def __init__(self) -> None:
        """Инициализация соединения с базой данных."""
        config = configparser.ConfigParser()
        config.read("config.ini")
        db = config["postgres"]

        self.conn = psycopg2.connect(
            host=db["host"],
            port=db["port"],
            database=db["database"],
            user=db["user"],
            password=db["password"],
        )

    def get_companies_and_vacancies_count(self) -> List[Tuple[str, int]]:
        """Список всех компаний и количество вакансий у каждой."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.company_name, COUNT(v.vacancy_id) AS vacancies_count
                FROM companies c
                LEFT JOIN vacancies v ON c.company_id = v.employer_id
                GROUP BY c.company_name
                ORDER BY vacancies_count DESC;
                """
            )
            return cur.fetchall()

    def get_all_vacancies(self) -> List[Tuple[str, str, Optional[int], Optional[int], str]]:
        """Список всех вакансий с указанием компании, зарплаты и ссылки."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.company_name, v.vacancy_name, v.salary_from, v.salary_to, v.vacancy_url
                FROM vacancies v
                JOIN companies c ON v.employer_id = c.company_id;
            """
            )
            rows = cur.fetchall()
            return rows

    def get_avg_salary(self) -> Optional[float]:
        """Средняя зарплата по всем вакансиям (берем среднее по salary_from и salary_to, если есть)."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT AVG((COALESCE(salary_from, 0) + COALESCE(salary_to,0))/2.0)
                FROM vacancies
                WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL;
            """
            )
            result = cur.fetchone()
            if result is not None and result[0] is not None:
                return float(result[0])
            return None

    def get_vacancies_with_higher_salary(self) -> List[Tuple[str, str, Optional[int], Optional[int], str]]:
        """Список вакансий с зарплатой выше средней."""
        avg_salary = self.get_avg_salary()
        with self.conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT c.company_name, v.vacancy_name, v.salary_from, v.salary_to, v.vacancy_url
                FROM vacancies v
                JOIN companies c ON v.employer_id = c.company_id
                WHERE (COALESCE(v.salary_from, 0) + COALESCE(v.salary_to, 0))/2.0 > %s;
            """,
                (avg_salary,),
            )
            return cursor.fetchall()

    def get_vacancies_with_keyword(self, keyword: str) -> List[Tuple[str, str, Optional[int], Optional[int], str]]:
        """Список вакансий, в названии которых встречается ключевое слово."""
        with self.conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT c.company_name, v.vacancy_name, v.salary_from, v.salary_to, v.vacancy_url
                FROM vacancies v
                JOIN companies c ON v.employer_id = c.company_id
                WHERE v.vacancy_name LIKE %s;
            """,
                (f"%{keyword}%",),
            )
            return cursor.fetchall()

    def close(self) -> None:
        """Остановка программы."""
        self.conn.close()
