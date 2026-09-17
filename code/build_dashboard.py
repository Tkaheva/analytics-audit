"""
Сборка dashboard.html с графиками Plotly.

Запуск:
    python code/build_dashboard.py

Результат:
    dashboard/dashboard.html
"""

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.io as pio

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / 'data'
DASH = BASE / 'dashboard'
DASH.mkdir(exist_ok=True)


def main():
    df = pd.read_csv(BASE / 'report_fixed.csv', sep=';', encoding='utf-8')
    works = pd.read_csv(DATA / 'works.csv', sep=';', encoding='utf-8')

    # KPI
    n_clients = df['client_id'].nunique()
    n_flights = len(df)
    prolonged = len(df[df['status'] == 'пролонгировано'])
    retention = prolonged / n_flights * 100
    gone = len(df[df['status'].isin(['отвал', 'непролонгировано'])])
    churn = gone / n_flights * 100

    # 1. Распределение статусов
    status_counts = df['status'].value_counts().reset_index()
    status_counts.columns = ['status', 'count']
    fig1 = px.pie(
        status_counts, names='status', values='count',
        title='Распределение статусов флайтов',
        color_discrete_sequence=px.colors.qualitative.Set2,
    )

    # 2. Доля пролонгации по услугам
    by_service = df.groupby(['service_type', 'status']).size().reset_index(name='count')
    fig2 = px.bar(
        by_service, x='service_type', y='count', color='status',
        title='Статусы по услугам',
        barmode='stack',
        color_discrete_sequence=px.colors.qualitative.Set2,
    )

    # 3. Динамика отгрузок по месяцам
    works['month'] = pd.to_datetime(works['month'])
    monthly = works.groupby('month')['amount'].sum().reset_index()
    fig3 = px.line(
        monthly, x='month', y='amount',
        title='Динамика отгрузок по месяцам (works.csv)',
        markers=True,
    )

    # 4. Флайты по клиентам (Gantt)
    df['flight_start'] = pd.to_datetime(df['flight_start'])
    df['flight_end'] = pd.to_datetime(df['flight_end'])
    df['label'] = df['client_id'].astype(str) + ' / ' + df['project_name']
    fig4 = px.timeline(
        df, x_start='flight_start', x_end='flight_end',
        y='label', color='status',
        title='Таймлайн флайтов по клиентам',
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig4.update_yaxes(autorange='reversed')

    # Собираем HTML
    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Дашборд удержания клиентов</title>
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
<style>
  body {{ font-family: -apple-system, Arial, sans-serif; margin: 0;
          background: #f4f6f8; color: #222; }}
  header {{ background: #1f77b4; color: #fff; padding: 20px 30px; }}
  header h1 {{ margin: 0; font-size: 22px; }}
  header .sub {{ opacity: 0.85; font-size: 13px; margin-top: 4px; }}
  .kpi {{ display: flex; gap: 16px; padding: 20px 30px; flex-wrap: wrap; }}
  .card {{ background: #fff; border-radius: 10px; padding: 18px 22px;
           box-shadow: 0 2px 6px rgba(0,0,0,0.08); flex: 1;
           min-width: 180px; }}
  .card .label {{ color: #666; font-size: 13px; }}
  .card .value {{ font-size: 30px; font-weight: 700; color: #1f77b4;
                  margin-top: 6px; }}
  .chart {{ background: #fff; border-radius: 10px; margin: 16px 30px;
            padding: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.08); }}
  footer {{ padding: 20px 30px; color: #888; font-size: 12px; }}
</style>
</head>
<body>
<header>
  <h1>Дашборд удержания клиентов</h1>
  <div class="sub">report_fixed.csv, report_generated_at = 2025-09-01</div>
</header>

<div class="kpi">
  <div class="card"><div class="label">Всего клиентов</div><div class="value">{n_clients}</div></div>
  <div class="card"><div class="label">Всего флайтов</div><div class="value">{n_flights}</div></div>
  <div class="card"><div class="label">Доля пролонгации</div><div class="value">{retention:.1f}%</div></div>
  <div class="card"><div class="label">Доля оттока</div><div class="value">{churn:.1f}%</div></div>
  <div class="card"><div class="label">Ушедших флайтов</div><div class="value">{gone}</div></div>
</div>

<div class="chart" id="c1"></div>
<div class="chart" id="c2"></div>
<div class="chart" id="c3"></div>
<div class="chart" id="c4"></div>

<footer>Сгенерировано code/build_dashboard.py. Данные вымышлены.</footer>

<script>
  var f1 = {pio.to_json(fig1)};
  var f2 = {pio.to_json(fig2)};
  var f3 = {pio.to_json(fig3)};
  var f4 = {pio.to_json(fig4)};
  Plotly.newPlot('c1', f1.data, f1.layout);
  Plotly.newPlot('c2', f2.data, f2.layout);
  Plotly.newPlot('c3', f3.data, f3.layout);
  Plotly.newPlot('c4', f4.data, f4.layout);
</script>
</body>
</html>
"""

    out = DASH / 'dashboard.html'
    out.write_text(html, encoding='utf-8')
    print(f'Дашборд собран: {out}')
    print(f'Клиентов: {n_clients}, флайтов: {n_flights}, '
          f'пролонгация: {retention:.1f}%, отток: {churn:.1f}%')


if __name__ == '__main__':
    main()
