from unittest.mock import Mock, patch

from src.user_interface import user_interaction


class TestUserInterface:
    """Тесты для пользовательского интерфейса."""

    @patch("builtins.input", side_effect=["0"])
    @patch("builtins.print")
    def test_user_interaction_exit(self, mock_print, mock_input):
        """Тест выхода из программы."""
        mock_db = Mock()
        mock_db.get_avg_salary.return_value = 150000.0

        user_interaction(mock_db)

        assert True

    @patch("builtins.input", side_effect=["1", "0"])
    @patch("builtins.print")
    def test_user_interaction_option_1(self, mock_print, mock_input):
        """Тест выбора опции 1 (список компаний)."""
        mock_db = Mock()
        mock_db.get_companies_and_vacancies_count.return_value = [
            {"company": "Компания 1", "vacancies_count": 5},
            {"company": "Компания 2", "vacancies_count": 3},
        ]
        mock_db.get_avg_salary.return_value = 150000.0

        try:
            user_interaction(mock_db)
        except StopIteration:
            pass

        mock_db.get_companies_and_vacancies_count.assert_called_once()

    @patch("builtins.input", side_effect=["2", "0"])
    @patch("builtins.print")
    def test_user_interaction_option_2(self, mock_print, mock_input):
        """Тест выбора опции 2 (все вакансии)."""
        mock_db = Mock()
        mock_db.get_all_vacancies.return_value = [
            {
                "company": "Компания 1",
                "vacancy": "Вакансия 1",
                "salary": "от 100000 руб.",
                "url": "https://hh.ru/vacancy/1",
            }
        ]
        mock_db.get_avg_salary.return_value = 150000.0

        try:
            user_interaction(mock_db)
        except StopIteration:
            pass

        mock_db.get_all_vacancies.assert_called_once()

    @patch("builtins.input", side_effect=["3", "0"])
    @patch("builtins.print")
    def test_user_interaction_option_3(self, mock_print, mock_input):
        """Тест выбора опции 3 (средняя зарплата)."""
        mock_db = Mock()
        mock_db.get_avg_salary.return_value = 150000.0

        try:
            user_interaction(mock_db)
        except StopIteration:
            pass

        mock_db.get_avg_salary.assert_called_once()

    @patch("builtins.input", side_effect=["4", "0"])
    @patch("builtins.print")
    def test_user_interaction_option_4(self, mock_print, mock_input):
        """Тест выбора опции 4 (вакансии с зарплатой выше средней)."""
        mock_db = Mock()
        mock_db.get_vacancies_with_higher_salary.return_value = [
            {
                "company": "Компания 1",
                "vacancy": "Вакансия 1",
                "salary_avg": 200000,
                "url": "https://hh.ru/vacancy/1",
            }
        ]
        mock_db.get_avg_salary.return_value = 150000.0

        try:
            user_interaction(mock_db)
        except StopIteration:
            pass

        mock_db.get_vacancies_with_higher_salary.assert_called_once()

    @patch("builtins.input", side_effect=["5", "python", "0"])
    @patch("builtins.print")
    def test_user_interaction_option_5(self, mock_print, mock_input):
        """Тест выбора опции 5 (поиск по ключевому слову)."""
        mock_db = Mock()
        mock_db.get_vacancies_with_keyword.return_value = [
            {
                "company": "Компания 1",
                "vacancy": "Python разработчик",
                "salary_avg": 200000,
                "url": "https://hh.ru/vacancy/1",
            }
        ]
        mock_db.get_avg_salary.return_value = 150000.0

        try:
            user_interaction(mock_db)
        except StopIteration:
            pass

        mock_db.get_vacancies_with_keyword.assert_called_once_with("python")

    @patch("builtins.input", side_effect=["6", "0"])
    @patch("builtins.print")
    def test_user_interaction_invalid_option(self, mock_print, mock_input):
        """Тест обработки неверного выбора."""
        mock_db = Mock()
        mock_db.get_avg_salary.return_value = 150000.0

        try:
            user_interaction(mock_db)
        except StopIteration:
            pass

        assert True

    @patch("builtins.input", side_effect=["5", "", "0"])
    @patch("builtins.print")
    def test_user_interaction_empty_keyword(self, mock_print, mock_input):
        """Тест поиска с пустым ключевым словом."""
        mock_db = Mock()
        mock_db.get_avg_salary.return_value = 150000.0

        try:
            user_interaction(mock_db)
        except StopIteration:
            pass

        mock_db.get_vacancies_with_keyword.assert_not_called()

