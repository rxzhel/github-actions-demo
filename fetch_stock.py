import os
from datetime import datetime, timedelta, timezone
import pandas as pd
import yfinance as yf

TICKERS = ["NVDA", "AMD"]
OUTPUT = "data/stock_prices.csv"

frames = []
for t in TICKERS:
    df = yf.Ticker(t).history(period="1mo", interval="1d", auto_adjust=False).reset_index()
    if df.empty:
        raise RuntimeError(f"ดึงข้อมูล {t} ไม่ได้")
    df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None).dt.date
    df["Ticker"] = t
    df = df[["Date", "Ticker", "Open", "High", "Low", "Close", "Adj Close", "Volume"]]
    before = len(df)
    df = df.dropna().drop_duplicates(subset=["Date", "Ticker"])   # ตรวจค่าว่างและข้อมูลซ้ำ
    print(f"{t}: ดึงได้ {before} แถว, ผ่านการตรวจสอบ {len(df)} แถว, วันล่าสุด {df['Date'].max()}")
    frames.append(df)

data = pd.concat(frames, ignore_index=True)
os.makedirs("data", exist_ok=True)
data.round(4).to_csv(OUTPUT, index=False)

now_th = datetime.now(timezone.utc) + timedelta(hours=7)
lines = ["## 📊 NVDA & AMD — ผลการทำงานอัตโนมัติ",
         f"รันเมื่อ {now_th:%Y-%m-%d %H:%M} (เวลาไทย)", "",
         "| หุ้น | วันที่ล่าสุด | ราคาปิด (USD) | เปลี่ยนแปลง 1 วัน | เปลี่ยนแปลง 1 เดือน |",
         "|---|---|---:|---:|---:|"]
for t, g in data.groupby("Ticker"):
    c = g.sort_values("Date")["Close"]
    lines.append(f"| {t} | {g['Date'].max()} | {c.iloc[-1]:,.2f} | {c.iloc[-1]/c.iloc[-2]-1:+.2%} | {c.iloc[-1]/c.iloc[0]-1:+.2%} |")
summary = "\n".join(lines)
print(summary)
if os.getenv("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
        f.write(summary + "\n")
