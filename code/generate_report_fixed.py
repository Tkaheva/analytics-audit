"""
Генерация report_fixed.csv из сырых данных.

Логика:
1. Загружаем report.csv, works.csv, projects.csv,
   projects_history.csv, service_changes.csv, service_terms.csv.
2. Для каждого клиента пересчитываем флайты:
   - определяем актуальную услугу на каждый месяц
     (с учётом service_changes.csv);
   - длину флайта берём из service_terms.csv;
   - группируем месяцы в флайты;
   - определяем статус.
3. Пишем report_fixed.csv в корень проекта.

Запуск:
    python code/generate_report_fixed.py
"""

from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / 'data'
OUT = BASE / 'report_fixed.csv'


def load_all():
    projects = pd.read_csv(DATA / 'projects.csv', sep=';', encoding='utf-8')
    history = pd.read_csv(DATA / 'projects_history.csv', sep=';', encoding='utf-8')
    changes = pd.read_csv(DATA / 'service_changes.csv', sep=';', encoding='utf-8')
    terms = pd.read_csv(DATA / 'service_terms.csv', sep=';', encoding='utf-8')
    works = pd.read_csv(DATA / 'works.csv', sep=';', encoding='utf-8')
    report = pd.read_csv(DATA / 'report.csv', sep=';', encoding='utf-8')
    return projects, history, changes, terms, works, report


def build_service_timeline(project_id, changes, projects, terms):
    """
    Возвращает DataFrame с колонками month, service_type, term_months
    для указанного project_id на каждый месяц.
    """
    proj = projects[projects['project_id'] == project_id]
    if proj.empty:
        return pd.DataFrame()

    base_service = proj.iloc[0]['service_type']
    base_term = proj.iloc[0]['term_months']

    ch = changes[changes['project_id'] == project_id].sort_values('month')
    changes_list = ch[['month', 'new_service_type']].values.tolist()

    return {
        'base_service': base_service,
        'base_term': int(base_term),
        'changes': changes_list,
    }


def service_for_month(project_id, month, info, terms):
    """Какая услуга была у проекта в указанном месяце."""
    service = info['base_service']
    for ch_month, new_service in info['changes']:
        if pd.to_datetime(month) >= pd.to_datetime(ch_month):
            service = new_service
    term = terms[terms['service_type'] == service]['term_months']
    term = int(term.iloc[0]) if len(term) else info['base_term']
    return service, term


def calc_flights(project_id, works, info, terms, report_generated_at):
    """
    Возвращает список флайтов для проекта.
    Флайт — последовательность месяцев подряд с amount > 0,
    длина не больше term_months.
    """
    w = works[works['project_id'] == project_id].copy()
    w['month'] = pd.to_datetime(w['month'])
    w = w.sort_values('month').reset_index(drop=True)

    flights = []
    i = 0
    flight_no = 1

    while i < len(w):
        # пропускаем строки с amount = 0 в начале
        if w.loc[i, 'amount'] == 0:
            i += 1
            continue

        start = w.loc[i, 'month']
        service, term = service_for_month(project_id, start, info, terms)

        # набираем term месяцев подряд
        months = []
        j = i
        expected = start
        while j < len(w) and len(months) < term:
            row = w.loc[j]
            if row['amount'] > 0:
                months.append(row['month'])
                expected = row['month'] + pd.DateOffset(months=1)
                j += 1
            else:
                # amount = 0: проверяем label
                label = str(row.get('label', '')).lower()
                if label in ('стоп', 'stop'):
                    # отвал внутри флайта
                    break
                j += 1

        if not months:
            i += 1
            continue

        last_active = max(months)
        flight_end = start + pd.DateOffset(months=term) - pd.DateOffset(months=1)

        # ищем СТОП внутри флайта
        stop_mask = (w['month'] >= start) & (w['month'] <= flight_end) & \
                    (w['label'].astype(str).str.lower().isin(['стоп', 'stop']))
        has_stop = stop_mask.any()

        # ищем следующий месяц с отгрузкой
        next_mask = w['month'] > flight_end
        has_next = next_mask.any()
        next_month = w[next_mask]['month'].min() if has_next else None

        # статус
        if has_stop:
            status = 'отвал'
        elif not has_next:
            # проверяем, не слишком ли близко flight_end к report_generated_at
            diff = (report_generated_at - flight_end).days
            if diff < 60:
                status = 'неизвестно'
            else:
                status = 'непролонгировано'
        else:
            # есть следующий флайт: проверяем, без перерыва ли
            expected_next = flight_end + pd.DateOffset(months=1)
            if next_month == expected_next:
                status = 'пролонгировано'
            else:
                status = 'непролонгировано'

        flights.append({
            'flight_no': flight_no,
            'service_type': service,
            'term_months': term,
            'flight_start': start,
            'flight_end': flight_end,
            'last_active_month': last_active,
            'status': status,
        })
        flight_no += 1
        i = j

    return flights


def main():
    projects, history, changes, terms, works, report = load_all()
    report_generated_at = pd.to_datetime(report['report_generated_at'].iloc[0])

    # 1. Определяем склейку проектов
    merged = {}   # new_id -> old_id
    for _, row in history.iterrows():
        merged[int(row['new_project_id'])] = int(row['project_id'])

    rows = []

    # 2. Проходим по всем уникальным клиентам
    seen = set()
    for _, proj in projects.iterrows():
        pid = int(proj['project_id'])
        if pid in seen:
            continue

        # определяем client_id и project_ids
        if pid in merged:
            old_id = merged[pid]
            client_id = pid
            project_ids = f"{old_id}|{pid}"
            seen.add(old_id)
        else:
            client_id = pid
            project_ids = str(pid)
        seen.add(pid)

        # берём отгрузки по обоим проектам, если склейка
        all_works = works[works['project_id'].isin(
            [int(x) for x in project_ids.split('|')]
        )].copy()

        # определяем «главный» project_id для услуги:
        # для склеек — новый
        main_pid = pid
        info = build_service_timeline(main_pid, changes, projects, terms)

        flights = calc_flights(main_pid, all_works, info, terms, report_generated_at)
        if not flights:
            continue

        # имя проекта
        proj_name = projects[projects['project_id'] == main_pid].iloc[0]['project_name']

        for f in flights:
            rows.append({
                'client_id': client_id,
                'project_ids': project_ids,
                'project_name': proj_name,
                'service_type': f['service_type'],
                'term_months': f['term_months'],
                'flight_no': f['flight_no'],
                'flight_start': f['flight_start'].strftime('%Y-%m-%d'),
                'flight_end': f['flight_end'].strftime('%Y-%m-%d'),
                'last_active_month': f['last_active_month'].strftime('%Y-%m-%d'),
                'status': f['status'],
                'report_generated_at': report_generated_at.strftime('%Y-%m-%d'),
                'comment': '',
            })

    df = pd.DataFrame(rows)
    df.to_csv(OUT, sep=';', index=False, encoding='utf-8')
    print(f'Записано: {OUT}')
    print(f'Строк: {len(df)}')
    print(df[['client_id', 'project_ids', 'flight_no', 'service_type',
              'flight_start', 'flight_end', 'status']].to_string(index=False))


if __name__ == '__main__':
    main()
