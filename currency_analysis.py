import requests
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import time

def get_currency_history(cur_id, currency_code, start_date, end_date):
    """
    cur_id: внутренний код валюты в API 
    currency_code: как называем валюту в наших данных 
    Возвращает список словарей {'currency': ..., 'date': ..., 'rate': ...}
    """
    url = f"https://api.nbrb.by/exrates/rates/dynamics/{cur_id}"
    params = {"startdate": start_date, "enddate": end_date}
    response = requests.get(url, params=params)

    if response.status_code != 200:
        print("Ошибка запроса (!=200)", response.status_code)
        return []

    data = response.json()

    result = []
    for item in data:
        date = item["Date"][:10]
        rate = item["Cur_OfficialRate"]
        if currency_code == "RUB":
            rate = rate / 100
        result.append({"currency": currency_code, "date": date, "rate": rate})

    time.sleep(1)
    return result

def save_to_db(data):
    conn = sqlite3.connect("rates.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rates (
            currency TEXT,
            date TEXT,
            rate REAL,
            PRIMARY KEY (currency, date)
        )
    """)

    for item in data:
        cursor.execute("INSERT OR REPLACE INTO rates (currency, date, rate) VALUES (?, ?, ?)", (item['currency'], item['date'], item['rate']))

    conn.commit()
    conn.close()

def monthly_averages():
    conn = sqlite3.connect("rates.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT currency, strftime('%Y-%m', date) AS month, AVG(rate)
        FROM rates
        GROUP BY currency, month
        ORDER BY currency, month
    """)

    monthly_rows = cursor.fetchall()

    for currency, month, rate in monthly_rows:
        print(currency, month, rate)

    conn.close()

def load_dataframe(currency):
    conn = sqlite3.connect("rates.db")
    df = pd.read_sql_query(
        "SELECT date, rate FROM rates WHERE currency = ? ORDER BY date",
        conn,
        params=(currency,)
    )
    conn.close()
    df["date"] = pd.to_datetime(df["date"])
    df["rolling_mean_30"] = df["rate"].rolling(window=30).mean()
    df["volatility_30"] = df["rate"].rolling(window=30).std()
    return df

def plot_rate(df):
    plt.figure(figsize=(12, 6))  # размер картинки в дюймах (ширина, высота)
    plt.plot(df["date"], df["rate"], label="USD rate")
    plt.plot(df["date"], df["rolling_mean_30"], label="Скользящее среднее (30 дней)")
    plt.title("USD/BYN: курс и скользящее среднее (30 дней)")
    plt.xlabel("Дата")
    plt.ylabel("Курс")
    plt.legend()
    plt.show()

def plot_comparison(currencies):
    plt.figure(figsize=(12, 6))

    for currency in currencies:
        df = load_dataframe(currency)
        normalized = (df["rate"] / df["rate"].iloc[0]) * 100
        plt.plot(df["date"], normalized, label=currency)

    plt.title("Сравнение динамики курсов (начало периода = 100)")
    plt.xlabel("Дата")
    plt.ylabel("Индекс (начало = 100)")
    plt.legend()
    plt.show()

def calc_correlation(currency1, currency2):
    df1 = load_dataframe(currency1)[["date", "rate"]].rename(columns={"rate": "rate_1"})
    df2 = load_dataframe(currency2)[["date", "rate"]].rename(columns={"rate": "rate_2"})

    merged = df1.merge(df2, on="date")

    correlation = merged["rate_1"].corr(merged["rate_2"])

    returns_1 = merged["rate_1"].pct_change()
    returns_2 = merged["rate_2"].pct_change()
    correlation_returns = returns_1.corr(returns_2)

    print(f"Корреляция {currency1}-{currency2} по уровням: {correlation:.3f}")
    print(f"Корреляция {currency1}-{currency2} по дневным изменениям: {correlation_returns:.3f}")

if __name__ == "__main__":
    all_data = (
    get_currency_history(431, "USD", "2023-08-01", "2024-08-01") +
    get_currency_history(431, "USD", "2024-08-01", "2025-08-01") +
    get_currency_history(451, "EUR", "2023-08-01", "2024-08-01") +
    get_currency_history(451, "EUR", "2024-08-01", "2025-08-01") +
    get_currency_history(456, "RUB", "2023-08-01", "2024-08-01") +
    get_currency_history(456, "RUB", "2024-08-01", "2025-08-01")
    )
    save_to_db(all_data)
    monthly_averages()
    df = load_dataframe('USD')
    plot_rate(df)
    plot_comparison(["USD", "EUR", "RUB"])  # сравнение всех трёх
    calc_correlation("USD", "EUR")
    calc_correlation("USD", "RUB")
    calc_correlation("EUR", "RUB")