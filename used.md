# Yahoo Finance Chart Generator — Verwendung (used.md)

## Grundlegende Syntax

```bash
python3 generate_static_chart.py <SYMBOL> <PERIOD> <OUTPUT_DATEI> [--static]
```

| Parameter | Beschreibung | Beispiel |
|-----------|--------------|----------|
| `SYMBOL` | Ticker-Symbol (Yahoo Finance) | `AAPL`, `MSFT`, `^GSPC`, `BTC-USD` |
| `PERIOD` | Zeitraum | `1mo`, `3mo`, `6mo`, `1y`, `2y`, `5y`, `max` |
| `OUTPUT_DATEI` | Name der HTML-Ausgabedatei | `AAPL_1y.html` |
| `--static` | Optional: Statisches Bild (kein JS/Interaktivität) | — |

---

## Beispiele

### Interaktive Charts (Standard)

```bash
# Apple 1 Jahr
python3 generate_static_chart.py AAPL 1y AAPL_1y.html

# Microsoft 6 Monate
python3 generate_static_chart.py MSFT 6mo MSFT_6mo.html

# S&P 500 5 Jahre
python3 generate_static_chart.py ^GSPC 5y SP500_5y.html

# Bitcoin 1 Jahr
python3 generate_static_chart.py BTC-USD 1y BTC_1y.html

# Tesla 3 Monate
python3 generate_static_chart.py TSLA 3mo TSLA_3mo.html

# NVIDIA max verfügbar
python3 generate_static_chart.py NVDA max NVDA_max.html
```

### Statische Charts (für Reports, E-Mail, PDF)

```bash
# Statisch = kein Zoom, kein Hover, kein JS, kleinere Datei
python3 generate_static_chart.py AAPL 1y AAPL_1y_static.html --static
python3 generate_static_chart.py MSFT 6mo MSFT_6mo_static.html --static
```

---

## Features im interaktiven Chart

| Feature | Beschreibung |
|---------|--------------|
| 🕯 **Candlesticks** | Open/High/Low/Close |
| 📈 **5 SMAs** | 200 (schwarz), 100 (blau), 50 (orange), 14 (grün), 8 (rot) |
| 📊 **Volume** | Balken + SMA 20 |
| 📉 **MACD** | MACD (12,26), Signal (9), Histogramm |
| 📐 **RSI (14)** | Mit **20/80 Lines** (nicht 30/70) |
| 🎯 **Stochastic (14,3)** | %K, %D mit **20/80 Lines** |
| 🎯 **Vertikale Linie** | Bei 1/8 von rechts (87.5% Timeline) |
| 🔍 **Synchroner Cursor** | Vertikale Linie über **ALLE 5 Subplots** beim Hovern |
| 🔄 **Reset-Button** | Setzt Zoom/Pan zurück |
| 📥 **PNG-Export** | Via Toolbar (Kamera-Icon) |
| ✏️ **Zeichentools** | Linien, Rechtecke, Kreise, Freihand |

---

## Bedienung im Browser

| Aktion | Tastatur/Maus |
|--------|---------------|
| **Zoom** | Mausrad drehen |
| **Bereich zoomen** | Linksklick + ziehen (Box-Select) |
| **Pan (verschieben)** | Toolbar → Hand-Icon → ziehen |
| **Reset Zoom** | Doppelklick in Chart **oder** 🔄 Reset-Button oben |
| **Tooltip** | Maus über Chart bewegen (vereint über alle Panels) |
| **PNG speichern** | Toolbar → Kamera-Icon |
| **Zeichnen** | Toolbar → Stift/Formen-Icons |

---

## Cache-Verhalten

- **Ort:** `./cache/<SYMBOL>_<PERIOD>.csv`
- **TTL:** 1 Stunde (danach neu von Yahoo Finance)
- **Manuell löschen:** `rm cache/AAPL_1y.csv`
- **Erzwungener Refresh:** `--static` Flag hat keinen Einfluss auf Cache

---

## Typische Workflows

### 1. Tägliche Analyse (interaktiv)
```bash
python3 generate_static_chart.py AAPL 1y AAPL_daily.html
xdg-open AAPL_daily.html
```

### 2. Wochenbericht (statisch für PDF)
```bash
python3 generate_static_chart.py ^GSPC 1y SP500_weekly.html --static
# → In LaTeX/Word/PDF einbinden
```

### 3. Multi-Symbol Vergleich (Batch)
```bash
for sym in AAPL MSFT GOOGL AMZN; do
  python3 generate_static_chart.py $sym 1y ${sym}_1y.html
done
```

### 4. Verschiedene Zeiträume für ein Symbol
```bash
python3 generate_static_chart.py AAPL 1mo AAPL_1mo.html
python3 generate_static_chart.py AAPL 3mo AAPL_3mo.html
python3 generate_static_chart.py AAPL 1y AAPL_1y.html
python3 generate_static_chart.py AAPL 5y AAPL_5y.html
```

---

## Troubleshooting

| Problem | Lösung |
|---------|--------|
| `ModuleNotFoundError: yfinance` | `pip install yfinance pandas plotly --break-system-packages` |
| Leerer Chart / "Keine Daten" | Symbol prüfen (Yahoo Finance Notation: `^GSPC` für Indizes, `BTC-USD` für Crypto) |
| Cache veraltet | `rm cache/*.csv` und neu laufen lassen |
| Datei zu groß (>10 MB) | `--static` Flag nutzen für statische Version |
| Kein Zoom im Browser | Interaktive Version ohne `--static` erzeugen |

---

## Dateigrößen (ca.)

| Typ | Größe | Use Case |
|-----|-------|----------|
| Interaktiv (5 MB) | ~5 MB | Browser-Analyse, Zoom, Hover |
| Statisch | ~100 KB | Reports, E-Mail, PDF, Archiven |

---

## Anpassung des Skripts

Wichtige Stellen in `generate_static_chart.py`:

```python
# Andere SMA-Perioden
for window in [200, 100, 50, 14, 8]:  # ← hier anpassen

# MACD Parameter
ema_12 = df["Close"].ewm(span=12, adjust=False).mean()  # ← 12
ema_26 = df["Close"].ewm(span=26, adjust=False).mean()  # ← 26
df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()  # ← 9

# RSI Periode
gain = delta.where(delta > 0, 0).rolling(window=14).mean()  # ← 14

# Stochastic Periode
low_14 = df["Low"].rolling(window=14).min()  # ← 14
df["Stoch_D"] = df["Stoch_K"].rolling(window=3).mean()  # ← 3

# Vertikale Linie Position (1/8 = 0.875)
line_idx = int(total_days * 0.875)  # ← 0.875 = 87.5%
```

---

## Lizenz

MIT — frei nutzbar, anpassbar, verteilbar.