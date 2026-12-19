# Segnali Forex su Telegram

Ogni ora (lun-ven) controlla EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, EURJPY e Oro su H1
e ti manda su Telegram ogni nuovo BUY/SELL con entrata, stop e target. Gira gratis su GitHub Actions.

## Configurazione (una volta sola)
1. Telegram → apri il tuo bot e premi **Start** (la chat viene trovata da sola).
2. GitHub → il repository → **Settings → Secrets and variables → Actions → New repository secret**:
   - `TELEGRAM_TOKEN` = il token
3. **Actions → Segnali Forex Telegram → Run workflow** → ricevi "✅ Bot collegato!".

Per cambiare le coppie modifica `PAIRS` in `segnali-forex/signals.py`.
Strategia: EMA9/EMA21 incrocio + filtro EMA200 + RSI. Stop 1.5×ATR, target 3×ATR.
I segnali sono indicativi, non consigli finanziari.
