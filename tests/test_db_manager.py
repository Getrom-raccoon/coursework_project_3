import pytest
from src.db_manager import DBManager


class TestDBManager:
    """Тесты для класса DBManager."""

    def test_init(self, test_db_manager):
        """Тест инициализации DBManager."""
        assert test_db_manager.conn is not None

    def test_get_companies_and_vacancies_count(self, test_db_with_data):
        """Тест получения списка компаний и количества вакансий."""
        db_manager = test_db_with_data
        companies = db_manager.get_companies_and_vacancies_count()

        assert len(companies) == 2
        for company in companies:
            assert 'company' in company
            assert 'vacancies_count' in company

    def test_get_all_vacancies(self, test_db_with_data):
        """Тест получения всех вакансий."""
        db_manager = test_db_with_data
        vacancies = db_manager.get_all_vacancies()

        assert len(vacancies) == 3
        for vacancy in vacancies:
            assert 'company' in vacancy
            assert 'vacancy' in vacancy
            assert 'salary' in vacancy
            assert 'url' in vacancy

    def test_get_avg_salary(self, test_db_with_data):
        """Тест расчета средней зарплаты."""
        db_manager = test_db_with_data
        avg_salary = db_manager.get_avg_salary()

        assert avg_salary == pytest.approx(191666.67, 0.01)

    def test_get_vacancies_with_higher_salary(self, test_db_with_data):
        """Тест получения вакансий с зарплатой выше средней."""
        db_manager = test_db_with_data
        vacancies = db_manager.get_vacancies_with_higher_salary()

        avg_salary = db_manager.get_avg_salary()

        for vacancy in vacancies:
            assert vacancy['salary_avg'] > avg_salary

        print(f"Средняя зарплата: {avg_salary}")
        print(f"Вакансий выше средней: {len(vacancies)}")
        for v in vacancies:
            print(f"  - {v['vacancy']}: {v['salary_avg']}")

        assert len(vacancies) == 2

    def test_get_vacancies_with_keyword(self, test_db_with_data):
        """Тест поиска вакансий по ключевому слову."""
        db_manager = test_db_with_data

        vacancies = db_manager.get_vacancies_with_keyword('Python')
        assert len(vacancies) == 1
        assert vacancies[0]['vacancy'] == 'Python разработчик'

        vacancies = db_manager.get_vacancies_with_keyword('разработчик')
        assert len(vacancies) == 2

    def test_get_vacancies_with_keyword_case_insensitive(self, test_db_with_data):
        """Тест поиска вакансий без учета регистра."""
        db_manager = test_db_with_data

        vacancies = db_manager.get_vacancies_with_keyword('python')
        assert len(vacancies) == 1

        vacancies = db_manager.get_vacancies_with_keyword('PYTHON')
        assert len(vacancies) == 1

    def test_close_connection(self, test_db_manager):
        """Тест закрытия соединения с БД."""
        db_manager = test_db_manager
        db_manager.close()

        assert db_manager.conn.closed == 1

    def test_context_manager(self):
        """Тест работы контекстного менеджера."""
        try:
            with DBManager(
                host="localhost",
                dbname="postgres",
                user="postgres",
                password="12345"
            ) as db:
                assert db.conn is not None
                assert db.conn.closed == 0
        except Exception as e:
            pytest.skip(f"Не удалось подключиться к БД: {e}")