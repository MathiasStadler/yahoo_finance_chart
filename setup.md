# Yahoo Finance Chart Generator — Setup

## Voraussetzungen

- **Python 3.8+**
- **pip** (Paketmanager)

## Installation

```bash
# 1. In den Projektordner wechseln
cd /home/hermes/yahoo_finance_chart

# 2. Abhängigkeiten installieren
pip install yfinance pandas plotly --break-system-packages
```

> **Hinweis:** `--break-system-packages` ist nötig auf Debian-basierten Systemen mit extern verwalteter Python-Umgebung. Alternativ: `python3 -m venv venv && source venv/bin/activate && pip install yfinance pandas plotly`

## Verzeichnisstruktur

```
yahoo_finance_chart/
├── generate_static_chart.py   # Haupt-Skript
├── AAPL_1y_full.html          # Beispiel: Vollständiger Chart (interaktiv)
├── AAPL_1y_interactive.html   # Beispiel: Nur Preis + SMAs + Volume (interaktiv)
├── AAPL_1y_static.html        # Beispiel: Statisches Bild (kein JS)
├── cache/                     # CSV-Cache (wird automatisch erstellt)
│   └── AAPL_1y.csv
├── setup.md                   # Diese Datei
└── used.md                    # Verwendungsbeispiele
```

## Schnelltest

```bash
python3 generate_static_chart.py AAPL 1y test.html
xdg-open test.html   # oder doppelklicken im Dateimanager
```

Erwartetes Ergebnis: Ein interaktiver Chart mit Candlesticks, 5 SMAs, Volume, MACD, RSI(20/80), Stochastic(20/80), synchronem vertikalem Cursor und Reset-Button.

## Abhängigkeiten (requirements.txt)

```text
yfinance>=0.2.0
pandas>=1.5.0
plotly>=5.15.0
```

Installation via:
```bash
pip install -r requirements.txt --break-system-packages
```