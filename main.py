import sys
from pathlib import Path

from src.api import HHAPI
from src.db_manager import DBManager
from src.user_interface import user_interaction
from src.utils import create_database, create_tables, save_data_to_database

current_dir = Path(__file__).parent
src_dir = current_dir / "src"
sys.path.append(str(src_dir))


def main():
    """Основная функция программы."""
    print("=" * 70)
    print("БАЗА ДАННЫХ ВАКАНСИЙ С HH.RU")
    print("=" * 70)

    # Список компаний для поиска
    companies_to_search = [
        "Яндекс",
        "VK",
        "Тинькофф",
        "Сбер",
        "Билайн",
        "Альфа-Банк",
        "МТС",
        "Kaspersky",
        "Авито",
        "Ozon",
    ]

    try:
        print("\n[1/5] ПОЛУЧЕНИЕ ДАННЫХ С HH.RU")
        print("-" * 70)

        hh_api = HHAPI()

        print("Поиск компаний на HH.ru...")
        employers = hh_api.search_companies(companies_to_search)

        if not employers:
            print("\nНе удалось найти компании. Проверьте подключение к интернету.")
            return 1

        # Получаем вакансии для каждой компании
        print("\nПолучение вакансий...")
        all_vacancies = []
        for employer in employers:
            vacancies = hh_api.get_company_vacancies(employer["id"], employer["name"])
            all_vacancies.extend(vacancies)

        print("\n" + "=" * 70)
        print(f"ПОЛУЧЕНО: {len(employers)} КОМПАНИЙ, {len(all_vacancies)} ВАКАНСИЙ")
        print("=" * 70)

        print("\n[2/5] СОЗДАНИЕ БАЗЫ ДАННЫХ")
        create_database()

        print("\n[3/5] СОЗДАНИЕ ТАБЛИЦ")
        create_tables()

        print("\n[4/5] СОХРАНЕНИЕ ДАННЫХ В БАЗУ")
        save_data_to_database(employers, all_vacancies)

        print("\n[5/5] ЗАПУСК ПОЛЬЗОВАТЕЛЬСКОГО ИНТЕРФЕЙСА")
        print("=" * 70)

        with DBManager() as db:
            user_interaction(db)

        print("\n" + "=" * 70)
        print("ПРОГРАММА УСПЕШНО ЗАВЕРШЕНА!")
        print("=" * 70)

        return 0

    except KeyboardInterrupt:
        print("\n\nПрограмма прервана пользователем")
        return 1

    except Exception as e:
        print(f"\nКРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

