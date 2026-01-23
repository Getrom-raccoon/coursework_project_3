import os
from typing import Any, Dict, List

import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql

load_dotenv()


def create_database() -> None:
    """Создает базу данных."""
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "postgres"),
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
        )
        conn.autocommit = True
        cursor = conn.cursor()

        db_name = os.getenv("DB_NAME", "hh_vacancies")

        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
        exists = cursor.fetchone()

        if not exists:
            cursor.execute(
                sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name))
            )
            print(f"Создана база данных: {db_name}")
        else:
            print(f"База данных {db_name} уже существует")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"Ошибка при создании БД: {e}")
        raise


def create_tables() -> None:
    """Создает таблицы в базе данных."""
    try:
        conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME", "hh_vacancies"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "postgres"),
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
        )
        conn.autocommit = True
        cursor = conn.cursor()

        cursor.execute("DROP TABLE IF EXISTS vacancies CASCADE")
        cursor.execute("DROP TABLE IF EXISTS employers CASCADE")

        cursor.execute(
            """
            CREATE TABLE employers (
                id VARCHAR(50) PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                url VARCHAR(500),
                open_vacancies INTEGER
            )
        """
        )

        cursor.execute(
            """
            CREATE TABLE vacancies (
                id VARCHAR(50) PRIMARY KEY,
                name VARCHAR(500) NOT NULL,
                url VARCHAR(500),
                salary_from INTEGER,
                salary_to INTEGER,
                salary_avg NUMERIC(10, 2),
                employer_id VARCHAR(50) NOT NULL,
                requirements TEXT,
                FOREIGN KEY (employer_id) REFERENCES employers(id) ON DELETE CASCADE
            )
            """
        )

        cursor.execute("CREATE INDEX idx_vacancies_employer ON vacancies(employer_id)")
        cursor.execute("CREATE INDEX idx_vacancies_salary ON vacancies(salary_avg)")
        cursor.execute("CREATE INDEX idx_vacancies_name ON vacancies(name)")

        print("Таблицы созданы успешно")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"Ошибка при создании таблиц: {e}")
        raise


def save_data_to_database(
    employers: List[Dict[str, Any]], vacancies: List[Dict[str, Any]]
) -> None:
    """Сохраняет данные в базу данных."""
    try:
        conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME", "hh_vacancies"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "postgres"),
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
        )
        conn.autocommit = True
        cursor = conn.cursor()

        for employer in employers:
            cursor.execute(
                """
                INSERT INTO employers (id, name, url, open_vacancies)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (id) DO UPDATE SET
                    name = EXCLUDED.name,
                    url = EXCLUDED.url,
                    open_vacancies = EXCLUDED.open_vacancies
            """,
                (
                    employer["id"],
                    employer["name"],
                    employer["url"],
                    employer["open_vacancies"],
                ),
            )

        # Сохраняем вакансии
        for vacancy in vacancies:
            cursor.execute(
                """
                INSERT INTO vacancies (id, name, url, salary_from, salary_to,
                                     salary_avg, employer_id, requirements)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO UPDATE SET
                    name = EXCLUDED.name,
                    url = EXCLUDED.url,
                    salary_from = EXCLUDED.salary_from,
                    salary_to = EXCLUDED.salary_to,
                    salary_avg = EXCLUDED.salary_avg,
                    employer_id = EXCLUDED.employer_id,
                    requirements = EXCLUDED.requirements
            """,
                (
                    vacancy["id"],
                    vacancy["name"],
                    vacancy["url"],
                    vacancy["salary_from"],
                    vacancy["salary_to"],
                    vacancy["salary_avg"],
                    vacancy["employer_id"],
                    vacancy["requirements"],
                ),
            )

        print(f"Данные сохранены: {len(employers)} компаний, {len(vacancies)} вакансий")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"Ошибка при сохранении данных: {e}")
        raise

