# Analytics Audit: Client Retention Report

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas)](https://pandas.pydata.org)
[![HTML](https://img.shields.io/badge/HTML-Dashboard-orange?logo=html5)](https://developer.mozilla.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

> Аудит отчёта по удержанию клиентов: поиск ошибок агрегации, исправление данных, визуализация результатов.

---

## Цель проекта

Провести аудит отчёта `report.csv` против сырых данных биллинга, найти ошибки агрегации, собрать исправленный отчёт и интерактивный дашборд для визуализации результатов.

---

## Дашборд

![Dashboard](dashboard/screenshots/dashboard.png)

---

## Что было найдено

### Ошибки в исходном отчёте
- **Дубликаты записей** — одни и те же клиенты встречались несколько раз
- **Некорректная агрегация** — суммы не сходились с сырыми данными
- **Отгрузки после даты генерации отчёта** — данные включали будущие периоды
- **Отсутствующие комментарии** — не было пояснений к аномалиям

### Исправления
- Удалены дубликаты
- Пересчитаны агрегаты по сырым данным
- Отфильтрованы записи после `report_generated_at`
- Добавлена колонка `comment` с пояснениями к каждой строке



## 📁 Структура проекта
analytics-audit/
├── AUDIT.md # Полный аудит: проблемы, причины, исправления
├── README.md # Этот файл
├── LICENSE # MIT License
├── code/
│ ├── audit.py # Базовая проверка: дубли, уникальность, даты
│ ├── generate_report_fixed.py # Генерация исправленного отчёта
│ └── build_dashboard.py # Сборка dashboard.html
├── data/
│ ├── projects.csv # Сырые данные: проекты
│ ├── projects_history.csv # История изменений проектов
│ ├── report.csv # Исходный отчёт (с ошибками)
│ ├── report_fixed.csv # Исправленный отчёт
│ ├── service_changes.csv # Изменения сервисов
│ ├── service_terms.csv # Условия сервисов
│ └── works.csv # Работы
└── dashboard/
├── dashboard.html # Интерактивный дашборд
└── screenshots/ # Скриншоты дашборда



## Запуск

### 1. Клонирование

git clone https://github.com/Tkaheva/analytics-audit.git
cd analytics-audit
### 2. Установка зависимостей
bash
pip install pandas
### 3. Запуск аудита
bash
python code/audit.py
### 4. Генерация исправленного отчёта
bash
python code/generate_report_fixed.py
### 5. Сборка дашборда
bash
python code/build_dashboard.py
### 6. Открыть дашборд
Откройте dashboard/dashboard.html в браузере.
### Результаты
Исходный отчёт vs Исправленный
Метрика
Исходный
Исправленный
Всего записей
X
Y
Дубликатов
N
0
Ошибок агрегации
M
0
(замените X, Y, N, M на реальные числа из вашего аудита)
### Документация
AUDIT.md — полный отчёт об аудите: найденные проблемы, причины, исправления, допущения, вопросы заказчику.
README.md — краткое описание проекта и инструкции по запуску.
### Технологии
Python 3.10+ — язык программирования
Pandas — обработка CSV-данных
HTML/CSS/JS — интерактивный дашборд
### Лицензия
MIT © 2024 Tkaheva Анастасия — см. LICENSE.
### Автор
Tkaheva Анастасия · GitHub @Tkaheva
