import os
from typing import Any, Dict, List

import psycopg2
from dotenv import load_dotenv

load_dotenv()


class DBManager:
    """Класс для управления базой данных вакансий."""

    def __init__(self, dbname=None, user=None, password=None, host=None, port=None):
        """Инициализация подключения к БД."""
        self.conn = psycopg2.connect(
            dbname=dbname or os.getenv("DB_NAME", "hh_vacancies"),
            user=user or os.getenv("DB_USER", "postgres"),
            password=password or os.getenv("DB_PASSWORD", "postgres"),
            host=host or os.getenv("DB_HOST", "localhost"),
            port=port or os.getenv("DB_PORT", "5432"),
        )
        self.conn.autocommit = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def close(self):
        """Закрывает соединение с БД."""
        if self.conn:
            self.conn.close()

    def get_companies_and_vacancies_count(self) -> List[Dict[str, Any]]:
        """
        Получает список всех компаний и количество вакансий.

        Returns:
            Список словарей с информацией о компаниях
        """
        try:
            with self.conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT e.name, COUNT(v.id) as vacancy_count
                    FROM employers e
                    LEFT JOIN vacancies v ON e.id = v.employer_id
                    GROUP BY e.id, e.name
                    ORDER BY vacancy_count DESC
                    """
                )

                results = []
                for row in cursor.fetchall():
                    results.append({"company": row[0], "vacancies_count": row[1]})

                return results

        except Exception as e:
            print(f"Ошибка при получении списка компаний: {e}")
            return []

    def get_all_vacancies(self) -> List[Dict[str, Any]]:
        """
        Получает список всех вакансий.

        Returns:
            Список вакансий с информацией
        """
        try:
            with self.conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT e.name as company_name, v.name as vacancy_name,
                           v.salary_from, v.salary_to, v.salary_avg, v.url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.id
                    ORDER BY v.salary_avg DESC NULLS LAST
                    """
                )

                results = []
                for row in cursor.fetchall():
                    salary_info = ""
                    if row[2] and row[3]:
                        salary_info = f"от {row[2]:,} до {row[3]:,} руб."
                    elif row[2]:
                        salary_info = f"от {row[2]:,} руб."
                    elif row[3]:
                        salary_info = f"до {row[3]:,} руб."
                    else:
                        salary_info = "не указана"

                    results.append(
                        {
                            "company": row[0],
                            "vacancy": row[1],
                            "salary": salary_info,
                            "url": row[5],
                        }
                    )

                return results

        except Exception as e:
            print(f"Ошибка при получении вакансий: {e}")
            return []

    def get_avg_salary(self) -> float:
        """
        Получает среднюю зарплату по всем вакансиям.

        Returns:
        Средняя зарплата
        """
        try:
            with self.conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT AVG(salary_avg)
                    FROM vacancies
                    WHERE salary_avg IS NOT NULL AND salary_avg > 0
                    """
                )

                result = cursor.fetchone()
                if result and result[0]:
                    return round(float(result[0]), 2)
                return 0.0

        except Exception as e:
            print(f"Ошибка при расчете средней зарплаты: {e}")
            return 0.0

    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        """
        Получает вакансии с зарплатой выше средней.

        Returns:
            Список вакансий
        """
        avg_salary = self.get_avg_salary()

        try:
            with self.conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT e.name, v.name, v.salary_avg, v.url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.id
                    WHERE v.salary_avg > %s
                    ORDER BY v.salary_avg DESC
                    """,
                    (avg_salary,),
                )

                results = []
                for row in cursor.fetchall():
                    results.append(
                        {
                            "company": row[0],
                            "vacancy": row[1],
                            "salary_avg": row[2],
                            "url": row[3],
                        }
                    )

                return results

        except Exception as e:
            print(f"Ошибка при поиске вакансий с высокой зарплатой: {e}")
            return []

    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Ищет вакансии по ключевому слову.

        Args:
            keyword: Ключевое слово для поиска

        Returns:
            Список найденных вакансий
        """
        try:
            with self.conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT e.name, v.name, v.salary_avg, v.url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.id
                    WHERE LOWER(v.name) LIKE %s
                    ORDER BY v.salary_avg DESC NULLS LAST
                    """,
                    (f"%{keyword.lower()}%",),
                )

                results = []
                for row in cursor.fetchall():
                    results.append(
                        {
                            "company": row[0],
                            "vacancy": row[1],
                            "salary_avg": row[2],
                            "url": row[3],
                        }
                    )

                return results

        except Exception as e:
            print(f"Ошибка при поиске по ключевому слову: {e}")
            return []

