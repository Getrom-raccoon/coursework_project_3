from unittest.mock import Mock, patch
from src.api import HHAPI


class TestHHAPI:
    """Тесты для класса HHAPI."""

    def test_init(self):
        """Тест инициализации класса."""
        api = HHAPI()
        assert api.session is not None
        assert 'User-Agent' in api.session.headers

    @patch('src.api.requests.Session.get')
    def test_search_companies_success(self, mock_get):
        """Тест успешного поиска компаний."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'items': [
                {
                    'id': '12345',
                    'name': 'Тестовая Компания',
                    'alternate_url': 'https://hh.ru/employer/12345',
                    'open_vacancies': 5
                }
            ]
        }
        mock_get.return_value = mock_response

        api = HHAPI()
        companies = api.search_companies(['Тестовая Компания'])

        assert len(companies) == 1
        assert companies[0]['id'] == '12345'
        assert companies[0]['name'] == 'Тестовая Компания'
        assert companies[0]['open_vacancies'] == 5

    @patch('src.api.requests.Session.get')
    def test_search_companies_not_found(self, mock_get):
        """Тест поиска компаний, когда компания не найдена."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'items': []}
        mock_get.return_value = mock_response

        api = HHAPI()
        companies = api.search_companies(['Несуществующая Компания'])

        assert len(companies) == 0

    @patch('src.api.requests.Session.get')
    def test_search_companies_api_error(self, mock_get):
        """Тест обработки ошибки API."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response

        api = HHAPI()
        companies = api.search_companies(['Компания'])

        assert len(companies) == 0

    @patch('src.api.requests.Session.get')
    def test_get_company_vacancies_success(self, mock_get):
        """Тест успешного получения вакансий компании."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'items': [
                {
                    'id': '67890',
                    'name': 'Тестовая Вакансия',
                    'alternate_url': 'https://hh.ru/vacancy/67890',
                    'salary': {
                        'from': 100000,
                        'to': 150000
                    },
                    'snippet': {
                        'requirement': 'Требования к кандидату'
                    }
                }
            ],
            'pages': 1
        }
        mock_get.return_value = mock_response

        api = HHAPI()
        vacancies = api.get_company_vacancies('12345', 'Тестовая Компания')

        assert len(vacancies) == 1
        vacancy = vacancies[0]
        assert vacancy['id'] == '67890'
        assert vacancy['name'] == 'Тестовая Вакансия'
        assert vacancy['salary_from'] == 100000
        assert vacancy['salary_to'] == 150000
        assert vacancy['salary_avg'] == 125000

    @patch('src.api.requests.Session.get')
    def test_get_company_vacancies_no_salary(self, mock_get):
        """Тест получения вакансий без указания зарплаты."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'items': [
                {
                    'id': '67890',
                    'name': 'Тестовая Вакансия',
                    'alternate_url': 'https://hh.ru/vacancy/67890',
                    'salary': None,
                    'snippet': {
                        'requirement': 'Требования'
                    }
                }
            ],
            'pages': 1
        }
        mock_get.return_value = mock_response

        api = HHAPI()
        vacancies = api.get_company_vacancies('12345', 'Тестовая Компания')

        assert len(vacancies) == 1
        vacancy = vacancies[0]
        assert vacancy['salary_from'] is None
        assert vacancy['salary_to'] is None
        assert vacancy['salary_avg'] is None

    @patch('src.api.requests.Session.get')
    def test_get_company_vacancies_api_error(self, mock_get):
        """Тест обработки ошибки API при получении вакансий."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response

        api = HHAPI()
        vacancies = api.get_company_vacancies('12345', 'Тестовая Компания')

        assert len(vacancies) == 0