"""
Аудит report.csv против сырых данных.

Запуск:
    python code/audit.py
"""

from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / 'data'


def load_all():
    projects = pd.read_csv(DATA / 'projects.csv', sep=';', encoding='utf-8')
    history = pd.read_csv(DATA / 'projects_history.csv', sep=';', encoding='utf-8')
    changes = pd.read_csv(DATA / 'service_changes.csv', sep=';', encoding='utf-8')
    terms = pd.read_csv(DATA / 'service_terms.csv', sep=';', encoding='utf-8')
    works = pd.read_csv(DATA / 'works.csv', sep=';', encoding='utf-8')
    report = pd.read_csv(DATA / 'report.csv', sep=';', encoding='utf-8')
    return projects, history, changes, terms, works, report


def main():
    projects, history, changes, terms, works, report = load_all()

    print('=== Загружено ===')
    print(f'projects:         {len(projects)} строк')
    print(f'projects_history: {len(history)} строк')
    print(f'service_changes:  {len(changes)} строк')
    print(f'service_terms:    {len(terms)} строк')
    print(f'works:            {len(works)} строк')
    print(f'report:           {len(report)} строк')

    print()
    print('=== Проверка 1: уникальность client_id + flight_no в report ===')
    dup = report[report.duplicated(subset=['client_id', 'flight_no'], keep=False)]
    if len(dup) > 0:
        print('НАЙДЕНЫ ДУБЛИ:')
        print(dup[['client_id', 'flight_no', 'flight_start', 'flight_end']].to_string(index=False))
    else:
        print('Дублей нет.')

    print()
    print('=== Проверка 2: уникальные client_id ===')
    print(f'В report.csv:    {report["client_id"].nunique()} уникальных client_id')
    print(f'В projects.csv:  {projects["project_id"].nunique()} уникальных project_id')
    print(f'Переездов:       {len(history)}')
    print(f'Ожидаемо клиентов: {projects["project_id"].nunique() - len(history)}')

    print()
    print('=== Проверка 3: отгрузки после report_generated_at ===')
    works['month'] = pd.to_datetime(works['month'])
    report_gen = pd.to_datetime(report['report_generated_at'].iloc[0])
    late = works[works['month'] > report_gen]
    if len(late) > 0:
        print(f'Есть отгрузки после {report_gen.date()}:')
        print(late[['project_id', 'month', 'amount']].to_string(index=False))
    else:
        print('Нет отгрузок после report_generated_at.')

    print()
    print('=== Проверка 4: смена услуги ===')
    print(changes.to_string(index=False))


if __name__ == '__main__':
    main()