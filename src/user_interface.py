from src.db_manager import DBManager


def user_interaction(db_manager: DBManager) -> None:
    """Основная функция взаимодействия с пользователем."""

    while True:
        print("\n" + "=" * 60)
        print("МЕНЮ РАБОТЫ С БАЗОЙ ДАННЫХ ВАКАНСИЙ")
        print("=" * 60)
        print("1.Список компаний и количество вакансий")
        print("2.Все вакансии")
        print("3.Средняя зарплата")
        print("4.Вакансии с зарплатой выше средней")
        print("5.Поиск вакансий по ключевому слову")
        print("0.Выход")
        print("=" * 60)

        choice = input("\nВыберите действие (0-5): ").strip()

        if choice == "0":
            print("\nДо свидания!")
            break

        elif choice == "1":
            print("\n" + "=" * 60)
            print("КОМПАНИИ И КОЛИЧЕСТВО ВАКАНСИЙ")
            print("=" * 60)

            companies = db_manager.get_companies_and_vacancies_count()
            if companies:
                for i, company in enumerate(companies, 1):
                    print(
                        f"{i}. {company['company']}: {company['vacancies_count']} вакансий"
                    )
            else:
                print("Нет данных")

        elif choice == "2":
            print("\n" + "=" * 60)
            print("ВСЕ ВАКАНСИИ")
            print("=" * 60)

            vacancies = db_manager.get_all_vacancies()
            if vacancies:
                for i, vacancy in enumerate(vacancies[:20], 1):
                    print(f"\n{i}. {vacancy['company']}")
                    print(f"   Должность: {vacancy['vacancy']}")
                    print(f"   Зарплата: {vacancy['salary']}")
                    print(f"   Ссылка: {vacancy['url']}")

                if len(vacancies) > 20:
                    print(f"\n... и еще {len(vacancies) - 20} вакансий")
            else:
                print("Нет вакансий")

        elif choice == "3":
            print("\n" + "=" * 60)
            print("СРЕДНЯЯ ЗАРПЛАТА")
            print("=" * 60)

            avg_salary = db_manager.get_avg_salary()
            print(f"Средняя зарплата по всем вакансиям: {avg_salary:,.2f} руб.")

        elif choice == "4":
            print("\n" + "=" * 60)
            print("ВАКАНСИИ С ЗАРПЛАТОЙ ВЫШЕ СРЕДНЕЙ")
            print("=" * 60)

            avg_salary = db_manager.get_avg_salary()
            print(f"Средняя зарплата: {avg_salary:,.2f} руб.")
            print("-" * 60)

            vacancies = db_manager.get_vacancies_with_higher_salary()
            if vacancies:
                for i, vacancy in enumerate(vacancies[:15], 1):
                    salary = (
                        f"{vacancy['salary_avg']:,.2f}"
                        if vacancy["salary_avg"]
                        else "не указана"
                    )
                    print(f"{i}. {vacancy['company']}")
                    print(f"   {vacancy['vacancy']}")
                    print(f"   Зарплата: {salary} руб.")
                    print(f"   Ссылка: {vacancy['url']}\n")

                if len(vacancies) > 15:
                    print(f"... и еще {len(vacancies) - 15} вакансий")
            else:
                print("Нет вакансий с зарплатой выше средней")

        elif choice == "5":
            keyword = input("\nВведите ключевое слово для поиска: ").strip()
            if keyword:
                print("\n" + "=" * 60)
                print(f"РЕЗУЛЬТАТЫ ПОИСКА: '{keyword.upper()}'")
                print("=" * 60)

                vacancies = db_manager.get_vacancies_with_keyword(keyword)
                if vacancies:
                    for i, vacancy in enumerate(vacancies, 1):
                        salary = (
                            f"{vacancy['salary_avg']:,.2f}"
                            if vacancy["salary_avg"]
                            else "не указана"
                        )
                        print(f"{i}. {vacancy['company']}")
                        print(f"   {vacancy['vacancy']}")
                        print(f"   Зарплата: {salary} руб.")
                        print(f"   Ссылка: {vacancy['url']}\n")
                else:
                    print(f"Вакансии по запросу '{keyword}' не найдены")
            else:
                print("Ключевое слово не введено")

        else:
            print("Неверный выбор. Введите число от 0 до 5.")

        if choice in ["1", "2", "3", "4", "5"]:
            input("\nНажмите Enter для продолжения...")

