import requests


def get_vacancies(company_ids: list) -> list[dict]:
    """Получение вакансий от определенных работодателей и сохранение."""
    vacancies_info = []
    for company_id in company_ids:
        company_url = "https://api.hh.ru/vacancies"
        params = {"employer_id": company_id, "page": 1, "per_page": 3}
        response = requests.get(company_url, params=params)
        if response.status_code != 200:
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
                    "employer_id": vacancy.get("employer") and vacancy["employer"].get("id"),
                    "employer_name": vacancy.get("employer") and vacancy["employer"].get("name"),
                    "salary_from": salary.get("from"),
                    "salary_to": salary.get("to"),
                    "vacancy_url": vacancy.get("alternate_url"),
                }
            )
    return vacancies_info


def get_companies(company_ids: list) -> list[dict]:
    """Получение списка определенных работодателей."""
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
                "area": company_info.get("area", {}).get("name"),
            }
        )
    return companies_info
