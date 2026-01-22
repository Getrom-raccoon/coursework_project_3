import requests
import time
from typing import Dict, List, Optional, Any


class HHAPI:
    """Класс для работы с API HeadHunter."""
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'CourseworkApp/1.0',
            'Accept': 'application/json'
        })

    def search_companies(self, company_names: List[str]) -> List[Dict[str, Any]]:
        """
        Ищет компании по списку названий.

        Returns:
            Список найденных компаний
        """
        companies = []

        for name in company_names:
            try:
                print(f"Поиск компании: {name}")

                params = {
                    'text': name,
                    'only_with_vacancies': True,
                    'per_page': 1,
                    'area': 113
                }

                response = self.session.get(
                    'https://api.hh.ru/employers',
                    params=params,
                    timeout=10
                )

                if response.status_code == 200:
                    data = response.json()
                    items = data.get('items', [])

                    if items:
                        company = items[0]
                        company_info = {
                            'id': str(company['id']),
                            'name': company['name'],
                            'url': company.get('alternate_url', ''),
                            'open_vacancies': company.get('open_vacancies', 0)
                        }
                        companies.append(company_info)
                        print(f"Найдено: {company['name']}")
                    else:
                        print(f"Не найдено")
                else:
                    print(f"Ошибка API: {response.status_code}")

                time.sleep(0.5)

            except Exception as e:
                print(f"Ошибка: {e}")
                continue

        return companies

    def get_company_vacancies(self, company_id: str, company_name: str) -> List[Dict[str, Any]]:
        """
        Получает вакансии компании.

        Returns:
            Список вакансий компании
        """
        vacancies = []
        page = 0
        max_pages = 2

        try:
            while page < max_pages:
                params = {
                    'employer_id': company_id,
                    'per_page': 50,
                    'page': page,
                    'area': 113,
                    'only_with_salary': True
                }

                response = self.session.get(
                    'https://api.hh.ru/vacancies',
                    params=params,
                    timeout=10
                )

                if response.status_code != 200:
                    break

                data = response.json()
                items = data.get('items', [])

                if not items:
                    break

                for item in items:
                    salary = item.get('salary', {})
                    salary_from = salary.get('from')
                    salary_to = salary.get('to')

                    avg_salary = None
                    if salary_from and salary_to:
                        avg_salary = (salary_from + salary_to) / 2
                    elif salary_from:
                        avg_salary = salary_from
                    elif salary_to:
                        avg_salary = salary_to

                    vacancy = {
                        'id': str(item['id']),
                        'name': item.get('name', ''),
                        'url': item.get('alternate_url', ''),
                        'salary_from': salary_from,
                        'salary_to': salary_to,
                        'salary_avg': avg_salary,
                        'employer_id': company_id,
                        'requirements': item.get('snippet', {}).get('requirement', '')[:300]
                    }
                    vacancies.append(vacancy)

                page += 1
                time.sleep(0.2)

            print(f"Получено вакансий: {len(vacancies)}")

        except Exception as e:
            print(f"Ошибка при получении вакансий: {e}")

        return vacancies