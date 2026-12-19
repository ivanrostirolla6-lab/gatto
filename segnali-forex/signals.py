"""Segnali Forex BUY/SELL su Telegram (timeframe H1).

BUY : EMA9 incrocia sopra EMA21, prezzo sopra EMA200, RSI 50-70
SELL: EMA9 incrocia sotto EMA21, prezzo sotto EMA200, RSI 30-50
Stop = 1.5 x ATR, Target = 3 x ATR
"""
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

PAIRS = {  # nome: simbolo Yahoo Finance
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X",
    "USDJPY": "USDJPY=X",
    "AUDUSD": "AUDUSD=X",
    "USDCAD": "USDCAD=X",
    "EURJPY": "EURJPY=X",
    "ORO (XAUUSD)": "GC=F",
}
SL_ATR, TP_ATR = 1.5, 3.0
STATE = Path(__file__).with_name("state.json")
TOKEN = os.getenv("TELEGRAM_TOKEN", "")
CHAT = os.getenv("TELEGRAM_CHAT_ID", "")


def find_chat_id(state: dict) -> str:
    """Se TELEGRAM_CHAT_ID non è impostato, prende la chat di chi ha premuto Start sul bot."""
    global CHAT
    if CHAT or not TOKEN:
        return CHAT
    CHAT = state.get("_chat_id", "")
    if CHAT:
        return CHAT
    try:
        upd = requests.get(f"https://api.telegram.org/bot{TOKEN}/getUpdates", timeout=15).json()
        for u in reversed(upd.get("result", [])):
            m = u.get("message") or {}
            if m.get("chat", {}).get("type") == "private":
                CHAT = str(m["chat"]["id"])
                state["_chat_id"] = CHAT
                print("Chat trovata automaticamente")
                break
    except Exception as e:
        print("Errore getUpdates:", e)
    if not CHAT:
        print("Nessuna chat: apri il bot su Telegram e premi Start")
    return CHAT


def send(text: str):
    print(text, "\n")
    if TOKEN and CHAT:
        r = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                          json={"chat_id": CHAT, "text": text}, timeout=15)
        if not r.ok:
            print("Errore Telegram:", r.text)


def indicators(df: pd.DataFrame) -> pd.DataFrame:
    c = df["close"]
    df["fast"] = c.ewm(span=9, adjust=False).mean()
    df["slow"] = c.ewm(span=21, adjust=False).mean()
    df["trend"] = c.ewm(span=200, adjust=False).mean()
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    df["rsi"] = 100 - 100 / (1 + up / dn.replace(0, 1e-12))
    prev = c.shift()
    tr = pd.concat([df["high"] - df["low"], (df["high"] - prev).abs(), (df["low"] - prev).abs()], axis=1).max(axis=1)
    df["atr"] = tr.ewm(alpha=1 / 14, adjust=False).mean()
    return df


def signal_at(df: pd.DataFrame, i: int) -> int:
    c, p = df.iloc[i], df.iloc[i - 1]
    if p.fast <= p.slow and c.fast > c.slow and c.close > c.trend and 50 <= c.rsi <= 70:
        return 1
    if p.fast >= p.slow and c.fast < c.slow and c.close < c.trend and 30 <= c.rsi <= 50:
        return -1
    return 0


def closed_bars(df: pd.DataFrame, now: datetime) -> pd.DataFrame:
    """Tiene solo le candele H1 già chiuse."""
    return df[df.index + timedelta(hours=1) <= now]


def digits(price: float) -> int:
    return 2 if price > 500 else 3 if price > 20 else 5


def fetch(symbol: str) -> pd.DataFrame:
    import yfinance as yf
    df = yf.download(symbol, period="60d", interval="1h", progress=False, auto_adjust=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.rename(columns=str.lower)[["open", "high", "low", "close"]].dropna()
    df.index = pd.to_datetime(df.index, utc=True)
    return df


def run(fetcher=fetch, now=None):
    now = now or datetime.now(timezone.utc)
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    find_chat_id(state)
    test = os.getenv("TEST", "").lower() == "true"
    summary = []

    for name, sym in PAIRS.items():
        try:
            df = closed_bars(indicators(fetcher(sym)), now)
        except Exception as e:
            print(f"{name}: errore dati {e}")
            continue
        if len(df) < 210:
            print(f"{name}: dati insufficienti")
            continue
        last = df.iloc[-1]
        n = digits(last.close)
        summary.append(f"{name}: {last.close:.{n}f} | {'rialzo ▲' if last.close > last.trend else 'ribasso ▼'} | RSI {last.rsi:.0f}")

        # controlla le ultime 3 candele chiuse (se GitHub ritarda una esecuzione non perdiamo segnali)
        for i in range(len(df) - 3, len(df)):
            ts = df.index[i]
            if ts.isoformat() <= state.get(name, "") or now - ts > timedelta(hours=4):
                continue
            sig = signal_at(df, i)
            if sig == 0:
                continue
            bar = df.iloc[i]
            px, a = bar.close, bar.atr
            sl = px - SL_ATR * a if sig == 1 else px + SL_ATR * a
            tp = px + TP_ATR * a if sig == 1 else px - TP_ATR * a
            send(f"{'🟢 BUY' if sig == 1 else '🔴 SELL'} {name}  (H1)\n"
                 f"Entrata: {px:.{n}f}\n"
                 f"Stop:    {sl:.{n}f}\n"
                 f"Target:  {tp:.{n}f}\n"
                 f"RSI {bar.rsi:.0f} | candela {ts:%d/%m %H:%M} UTC")
            state[name] = ts.isoformat()

    if test or (CHAT and not state.get("_welcomed")):
        state["_welcomed"] = True
        send("✅ Bot collegato! Ti scriverò qui ogni nuovo BUY/SELL.\n\nSituazione ora:\n" + "\n".join(summary))
    STATE.write_text(json.dumps(state, indent=2))


if __name__ == "__main__":
    run()
