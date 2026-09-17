
# Тестовое задание: аудит отчёта по удержанию клиентов

## Что это

Аудит чужого отчёта `report.csv` против сырых данных биллинга.
Найдены ошибки агрегации, собран исправленный отчёт и дашборд.

## Структура

- `AUDIT.md` — полный аудит: проблемы, причины, исправления, допущения, вопросы заказчику.
- `report_fixed.csv` — исправленный отчёт (та же структура + колонка `comment`).
- `code/audit.py` — базовая проверка: дубли, уникальность, отгрузки после `report_generated_at`.
- `code/generate_report_fixed.py` — генерация `report_fixed.csv` из сырых данных.
- `code/build_dashboard.py` — сборка `dashboard/dashboard.html`.
- `dashboard/dashboard.html` — дашборд по исправленным данным.
- `dashboard/screenshots/` — скриншоты дашборда.
- `data/
├── projects.csv
├── projects_history.csv
├── report.csv
├── service_changes.csv
├── service_terms.csv
└── works.csv
