# Segnali Forex su Telegram

Ogni ora (lun-ven) controlla EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, EURJPY e Oro su H1
e ti manda su Telegram ogni nuovo BUY/SELL con entrata, stop e target. Gira gratis su GitHub Actions.

## Configurazione (una volta sola)
1. Telegram → **@BotFather** → `/newbot` → copia il **token**. Poi scrivi "ciao" al tuo nuovo bot.
2. Telegram → **@userinfobot** → copia il tuo **Id** (numero).
3. GitHub → il repository → **Settings → Secrets and variables → Actions → New repository secret**:
   - `TELEGRAM_TOKEN` = il token
   - `TELEGRAM_CHAT_ID` = il numero
4. **Actions → Segnali Forex Telegram → Run workflow** → ricevi "✅ Bot collegato!".

Per cambiare le coppie modifica `PAIRS` in `segnali-forex/signals.py`.
Strategia: EMA9/EMA21 incrocio + filtro EMA200 + RSI. Stop 1.5×ATR, target 3×ATR.
I segnali sono indicativi, non consigli finanziari.
