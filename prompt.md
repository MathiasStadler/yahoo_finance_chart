# Prompt für Yahoo Finance Chart Generator

## System Prompt

Du bist ein Python-Entwickler, der ein **standalone HTML-Chart-Tool** für Yahoo Finance-Daten erstellt. Das Tool muss **ohne Server, ohne WebSocket, ohne externe Dependencies zur Laufzeit** funktionieren.

---

## User Prompt

```
Erstelle ein Python-Skript `generate_static_chart.py`, das eine **vollständig standalone HTML-Datei** mit einem Finanz-Chart generiert. Die HTML-Datei muss per Doppelklick im Browser öffnen und **ohne Internet-Verbindung** (bis auf initialen Daten-Download) funktionieren.

### Kern-Anforderungen:

**1. Datenquelle & Caching**
- Yahoo Finance via `yfinance` (Symbol + Period: 1mo, 3mo, 6mo, 1y, 2y, 5y, max)
- CSV-Cache unter `./cache/<SYMBOL>_<PERIOD>.csv` mit 1h TTL
- Automatischer Refresh bei abgelaufenem Cache

**2. Technische Indikatoren (alle in Pandas berechnet, KEIN JS):**
- **SMAs:** 200, 100, 50, 14, 8 (farbig: schwarz, blau, orange, grün, rot)
- **Volume:** Balken + SMA 20
- **MACD (12, 26, 9):** MACD-Linie, Signal-Linie, Histogramm (grün/rot)
- **RSI (14):** Mit **20/80 Lines** (nicht Standard 30/70), 50er Mittellinie
- **Stochastic (14, 3):** %K und %D mit **20/80 Lines**

**3. Chart-Layout (5 Subplots, shared X-Axis):**
```
Row 1 (45%): Preis + Candlesticks + 5 SMAs
Row 2 (15%): Volume + Vol SMA 20
Row 3 (15%): MACD + Histogramm + Null-Linie
Row 4 (12.5%): RSI (0-100) + 20/80 Lines
Row 5 (12.5%): Stochastic (0-100) + 20/80 Lines
```

**4. Spezielle Features:**
- **Vertikale Linie** bei 1/8 von rechts (87.5% der Timeline) — gestrichelt, grau, mit "1/8" Label
- **Synchronisierter vertikaler Cursor (Spike)** über ALLE 5 Subplots beim Hovern:
  - `spikemode: "across"`, `spikesnap: "cursor"`, `spikedash: "solid"` (X-Achse)
  - Horizontale Spikes pro Subplot: `spikedash: "dot"` (Y-Achsen)
- **Reset-Button** oben rechts ("🔄 Reset Zoom") — setzt xaxis.range, yaxis.range, dragmode zurück
- **Plotly.js eingebettet** (`include_plotlyjs=True`) — KEIN CDN-Link
- **Interaktivität:** Zoom (Mausrad), Box-Select, Pan, Doppelklick=Reset, Toolbar, PNG-Export, Zeichentools

**5. CLI-Interface:**
```bash
python3 generate_static_chart.py <SYMBOL> <PERIOD> <OUTPUT.html> [--static]
```
- `--static` Flag: `staticPlot=True`, `displayModeBar=False` → reines Bild, ~100 KB

**6. Output:**
- HTML-Datei mit Meta-Header (Symbol, Period, letzter Kurs, Datum, Datenpunkte, Generierungszeit)
- Vollständig selbstständig — funktioniert offline nach Erstellung

**7. Code-Qualität:**
- Funktionen: `fetch_data()`, `add_indicators()`, `build_chart()`
- Type Hints, Docstrings, Fehlerbehandlung (leere Daten)
- Keine Hardcoded-Werte für Indikator-Parameter (leicht anpassbar)

### Beispiel-Aufruf:
```bash
python3 generate_static_chart.py AAPL 1y AAPL_1y_full.html
python3 generate_static_chart.py MSFT 6mo MSFT_6mo.html --static
```

### Erwartete Dateigrößen:
- Interaktiv: ~5 MB (Plotly.js ~3.5 MB embedded)
- Statisch: ~100 KB

---

### Nicht erwünscht:
- ❌ Streamlit, Flask, Django oder anderer Web-Server
- ❌ WebSocket, Server-Sent Events
- ❌ Externe JS-Libs zur Laufzeit (Plotly.js MUSS embedded sein)
- ❌ `st.plotly_chart` (braucht WebSocket)
- ❌ CDN-Links für Plotly.js
- ❌ Komplexe Klassen-Hierarchien — funktional, flach, lesbar
```

---

## Erwartete Dateien nach Ausführung

```
/home/hermes/yahoo_finance_chart/
├── generate_static_chart.py   # Das Skript
├── AAPL_1y_full.html          # Interaktiv, alle Indikatoren
├── AAPL_1y_interactive.html   # Nur Preis+SMAs+Volume
├── AAPL_1y_static.html        # Statisch (--static)
├── cache/
│   └── AAPL_1y.csv            # CSV-Cache
├── setup.md                   # Installations-Anleitung
├── used.md                    # Verwendungsbeispiele
└── prompt.md                  # Diese Datei
```

---

## Test-Kriterien (Definition of Done)

| Kriterium | Test |
|-----------|------|
| HTML öffnet per Doppelklick | `xdg-open AAPL_1y_full.html` |
| Keine Netzwerk-Requests im Browser (DevTools → Network) | Nur initiale Daten via yfinance beim Script-Lauf |
| Vertikaler Cursor sync über alle 5 Panels | Maus bewegen → graue Linie überall同步 |
| Reset-Button funktioniert | Klick → Zoom zurück auf Start |
| RSI zeigt 20/80 Lines | Nicht 30/70 |
| Stochastic zeigt 20/80 Lines | Nicht 30/70 |
| Vertikale Linie bei 87.5% | "1/8" Label oben rechts |
| `--static` erzeugt kleine Datei | < 200 KB, keine Interaktivität |
| Cache funktioniert | 2. Lauf deutlich schneller |

---

## Anpassbare Parameter (im Code clearly marked)

```python
# SMAs
SMA_WINDOWS = [200, 100, 50, 14, 8]

# MACD
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9

# RSI
RSI_PERIOD = 14
RSI_OVERBOUGHT = 80   # Nicht 70!
RSI_OVERSOLD = 20     # Nicht 30!

# Stochastic
STOCH_PERIOD = 14
STOCH_SMOOTH = 3
STOCH_OVERBOUGHT = 80
STOCH_OVERSOLD = 20

# Vertikale Linie Position
VLINE_POSITION = 0.875  # 87.5% = 1/8 von rechts

# Cache TTL
CACHE_TTL_HOURS = 1
```