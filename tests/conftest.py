import os
import time

import psycopg2
import pytest

from src.db_manager import DBManager

DB_PASSWORD = os.getenv("DB_PASSWORD", "12345")


@pytest.fixture
def test_db_manager():
    """Фикстура для создания менеджера БД для тестов."""
    import uuid

    db_name = f"test_vacancies_{uuid.uuid4().hex[:8]}"

    try:
        conn = psycopg2.connect(
            host="localhost",
            dbname="postgres",
            user="postgres",
            password=DB_PASSWORD,
            port=5432,
        )
        conn.autocommit = True
        cursor = conn.cursor()

        cursor.execute(
            f"""
            SELECT pg_terminate_backend(pg_stat_activity.pid)
            FROM pg_stat_activity
            WHERE pg_stat_activity.datname = '{db_name}'
            AND pid <> pg_backend_pid();
        """
        )

        cursor.execute(f"DROP DATABASE IF EXISTS {db_name}")
        cursor.execute(f"CREATE DATABASE {db_name}")
        cursor.close()
        conn.close()

        db = DBManager(
            host="localhost",
            dbname=db_name,
            user="postgres",
            password=DB_PASSWORD,
            port=5432,
        )

        yield db

        db.close()

        time.sleep(0.1)

        conn = psycopg2.connect(
            host="localhost",
            dbname="postgres",
            user="postgres",
            password=DB_PASSWORD,
            port=5432,
        )
        conn.autocommit = True
        cursor = conn.cursor()

        cursor.execute(
            f"""
            SELECT pg_terminate_backend(pg_stat_activity.pid)
            FROM pg_stat_activity
            WHERE pg_stat_activity.datname = '{db_name}'
            AND pid <> pg_backend_pid();
        """
        )

        cursor.execute(f"DROP DATABASE IF EXISTS {db_name}")
        cursor.close()
        conn.close()

    except Exception as e:
        pytest.skip(f"Не удалось создать тестовую БД: {e}")


@pytest.fixture
def test_db_with_data(test_db_manager):
    """Фикстура с заполненной данными БД."""
    try:
        test_db_manager.conn.autocommit = True
        cursor = test_db_manager.conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS employers (
                id VARCHAR(20) PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                url TEXT,
                open_vacancies INTEGER
            )
        """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS vacancies (
                id VARCHAR(20) PRIMARY KEY,
                employer_id VARCHAR(20) REFERENCES employers(id),
                name VARCHAR(200) NOT NULL,
                salary_from INTEGER,
                salary_to INTEGER,
                salary_avg INTEGER,
                currency VARCHAR(10),
                requirements TEXT,
                url TEXT
            )
        """
        )

        cursor.execute(
            """
            INSERT INTO employers (id, name, url, open_vacancies)
            VALUES
                ('12345', 'Тестовая Компания', 'https://hh.ru/employer/12345', 10),
                ('54321', 'Другая Компания', 'https://hh.ru/employer/54321', 5)
            ON CONFLICT (id) DO NOTHING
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
        cursor.close()
        return test_db_manager
    except Exception as e:
        pytest.skip(f"Не удалось заполнить БД данными: {e}")

