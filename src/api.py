import requests
import json
import os

# Создание и сохранение пути, файлов
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(ROOT_DIR, "data_hh")
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)




def get_vacancies(company_ids: list) -> list[dict]:
    """Получение вакансий от определенных работодателей и сохранение их в JSON."""
    vacancies_info = []
    for company_id in company_ids:
        company_url = f"https://api.hh.ru/vacancies"
        params = {
            "employer_id" : company_id,
            "page" : 1,
            "per_page" : 3
        }
        response = requests.get(company_url, params=params)
        if response.status_code !=200:
            print(f"Error getting vacancies for {company_id}. Status code: {response.status_code}")
            continue
        vacancies = response.json().get("items", [])
        for vacancy in vacancies:
            salary = vacancy.get("salary") or {}
            vacancies_info.append(
                {
                    "vacancy_id": vacancy.get("id"),
                    "vacancy_name": vacancy.get("name"),
                    "address": vacancy.get("address") and vacancy["address"].get("city"),
                    "employer_id" : vacancy.get("employer") and vacancy["employer"].get("id"),
                    "employer_name" : vacancy.get("employer") and vacancy["employer"].get("name"),
                    "salary_from" : salary.get("from"),
                    "salary_to" : salary.get("to"),
                    "vacancy_url" : vacancy.get("alternate_url")
                }
            )
    file_path = os.path.join(DATA_DIR, "vacancies.json")
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(vacancies_info, f, ensure_ascii=False, indent=4)
    return vacancies_info



def get_companies(company_ids: list) -> list[dict]:
    """Получение списка определенных работодателей и сохранение их в JSON."""
    companies_info = []
    for company_id in company_ids:
        company_url = f"https://api.hh.ru/employers/{company_id}"
        response = requests.get(company_url)
        if response.status_code != 200:
            print(f"Error getting companies for {company_id}. Status code: {response.status_code}")
            continue
        company_info = response.json()
        companies_info.append(
        {
             "company_id": company_info.get("id"),
             "company_name": company_info.get("name"),
             "open_vacancies": company_info.get("open_vacancies"),
             "area": company_info.get("area", {}).get("name")
        }
        )
    file_path = os.path.join(DATA_DIR, "companies.json")
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(companies_info, f, ensure_ascii=False, indent=4)
    return companies_info


# Выбранные работодатели из hh.ru
company_ids = [2180, 49357, 127256, 1942336, 4716984,
               2476133, 80, 3529, 6093775, 3345, 4181]
if __name__ == "__main__":
    vacancies_info = get_vacancies(company_ids)
    companies_info = get_companies(company_ids)