from typing import Any, Dict, List
import time


import requests


class HHAPI:
    """Класс для работы с API HeadHunter."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(
            {"User-Agent": "CourseworkApp/1.0", "Accept": "application/json"}
        )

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
                    "text": name,
                    "only_with_vacancies": True,
                    "per_page": 1,
                    "area": 113,
                }

                response = self.session.get(
                    "https://api.hh.ru/employers", params=params, timeout=10
                )

                if response.status_code == 200:
                    data = response.json()
                    items = data.get("items", [])

                    if items:
                        company = items[0]
                        company_info = {
                            "id": str(company["id"]),
                            "name": company["name"],
                            "url": company.get("alternate_url", ""),
                            "open_vacancies": company.get("open_vacancies", 0),
                        }
                        companies.append(company_info)
                        print(f"Найдено: {company['name']}")
                    else:
                        print("Не найдено")
                else:
                    print(f"Ошибка API: {response.status_code}")

                time.sleep(0.5)

            except Exception as e:
                print(f"Ошибка: {e}")
                continue

        return companies

    def get_company_vacancies(self, employer_id, company_name):
        vacancies = []
        page = 0
        while True:
            params = {"employer_id": employer_id, "page": page, "per_page": 100}
            response = self.session.get("https://api.hh.ru/vacancies", params=params)
            if response.status_code != 200:
                print(f"Ошибка при получении вакансий: {response.status_code}")
                break

            data = response.json()
            items = data.get("items", [])
            if not items:
                break

            for item in items:
                salary_data = item.get("salary")
                if salary_data:
                    salary_from = salary_data.get("from")
                    salary_to = salary_data.get("to")
                    # Нормализация
                    if salary_from is None:
                        salary_from = salary_to
                    if salary_to is None:
                        salary_to = salary_from
                    salary_avg = (
                        (salary_from + salary_to) // 2
                        if salary_from and salary_to
                        else None
                    )
                else:
                    salary_from = salary_to = salary_avg = None

                vacancies.append(
                    {
                        "employer_id": employer_id,
                        "id": item["id"],
                        "name": item["name"],
                        "requirements": item.get("snippet", {}).get("requirement", ""),
                        "salary_from": salary_from,
                        "salary_to": salary_to,
                        "salary_avg": salary_avg,
                        "url": item["alternate_url"],
                    }
                )

            # Проверка завершения пагинации
            pages = data.get("pages", 1)
            if page >= pages - 1:
                break
            page += 1

        return vacancies

