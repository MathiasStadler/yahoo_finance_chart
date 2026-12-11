#!/usr/bin/env python3
"""
Generiert eine komplett standalone HTML-Datei mit dem Chart.
Funktioniert überall: Browser, curl, wget, Browser-Tool — KEIN WebSocket, KEIN Streamlit, KEIN JS-Framework nötig.
Jetzt mit: MACD, RSI (20/80), Stochastic, Vertikale Linie bei 1/8 rechts!
ALLES SELF-CONTAINED (keine externen Links/CDN).
"""
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from datetime import datetime, timedelta

CACHE_DIR = "cache"
os.makedirs(CACHE_DIR, exist_ok=True)

def fetch_data(symbol: str, period: str = "1y") -> pd.DataFrame:
    cache_file = os.path.join(CACHE_DIR, f"{symbol}_{period}.csv")
    if os.path.exists(cache_file):
        mtime = datetime.fromtimestamp(os.path.getmtime(cache_file))
        if datetime.now() - mtime < timedelta(hours=1):
            return pd.read_csv(cache_file, index_col=0, parse_dates=True)
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period, interval="1d")
    if not df.empty:
        df.to_csv(cache_file)
    return df

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Fügt alle technischen Indikatoren hinzu."""
    df = df.copy()
    
    # SMAs
    for window in [200, 100, 50, 14, 8]:
        df[f"SMA_{window}"] = df["Close"].rolling(window=window).mean()
    df["Volume_SMA_20"] = df["Volume"].rolling(window=20).mean()
    
    # MACD (12, 26, 9)
    ema_12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema_26 = df["Close"].ewm(span=26, adjust=False).mean()
    df["MACD"] = ema_12 - ema_26
    df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_Hist"] = df["MACD"] - df["MACD_Signal"]
    
    # RSI (14) mit 20/80 Lines
    delta = df["Close"].diff()
    gain = delta.where(delta > 0, 0).rolling(window=14).mean()
    loss = -delta.where(delta < 0, 0).rolling(window=14).mean()
    rs = gain / loss
    df["RSI"] = 100 - (100 / (1 + rs))
    
    # Stochastic (14, 3)
    low_14 = df["Low"].rolling(window=14).min()
    high_14 = df["High"].rolling(window=14).max()
    df["Stoch_K"] = 100 * (df["Close"] - low_14) / (high_14 - low_14)
    df["Stoch_D"] = df["Stoch_K"].rolling(window=3).mean()
    
    return df

def build_chart(symbol: str = "AAPL", period: str = "1y", interactive: bool = True) -> str:
    """Gibt komplettes HTML als String zurück.
    
    Args:
        symbol: Ticker-Symbol (z.B. AAPL, MSFT, ^GSPC)
        period: Zeitraum (1mo, 3mo, 6mo, 1y, 2y, 5y, max)
        interactive: True = Zoom/Pan/Toolbar aktiv, False = statisches Bild
    """
    df = fetch_data(symbol, period)
    if df.empty:
        return f"<html><body><h1>Keine Daten für {symbol}</h1></body></html>"
    
    df = add_indicators(df)
    
    # Originale X/Y-Ranges für Reset speichern
    x_min, x_max = df.index[0], df.index[-1]
    y_min = float(df["Low"].min() * 0.98)
    y_max = float(df["High"].max() * 1.02)
    vol_max = float(df["Volume"].max() * 1.1)
    
    # Vertikale Linie bei 1/8 von rechts (87.5% der Timeline)
    total_days = len(df)
    line_idx = int(total_days * 0.875)
    vline_x = df.index[line_idx] if line_idx < total_days else x_max
    
    # 5 Subplots: Price+SMAs, Volume, MACD, RSI, Stochastic
    fig = make_subplots(
        rows=5, cols=1, shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.45, 0.15, 0.15, 0.125, 0.125],
        subplot_titles=(
            f"{symbol} — Preis + SMAs",
            "Volume",
            "MACD (12,26,9)",
            "RSI (14) — 20/80",
            "Stochastic (14,3)"
        )
    )
    
    # === ROW 1: Candlestick + SMAs ===
    fig.add_trace(go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"], name="Preis",
        increasing_line_color="#26a69a", decreasing_line_color="#ef5350"
    ), row=1, col=1)
    
    # SMAs
    colors = {200: "black", 100: "blue", 50: "orange", 14: "green", 8: "red"}
    for window, color in colors.items():
        col = f"SMA_{window}"
        if col in df.columns:
            fig.add_trace(go.Scatter(
                x=df.index, y=df[col], name=f"SMA {window}",
                line=dict(color=color, width=1.2), opacity=0.8
            ), row=1, col=1)
    
    # Vertikale Linie bei 1/8 rechts
    fig.add_vline(
        x=vline_x, line_dash="dash", line_color="gray", line_width=1,
        annotation_text="1/8", annotation_position="top right",
        annotation_font_size=10, annotation_font_color="gray",
        row=1, col=1
    )
    
    # === ROW 2: Volume ===
    fig.add_trace(go.Bar(
        x=df.index, y=df["Volume"], name="Volume",
        marker_color="rgba(100,100,255,0.5)", showlegend=False
    ), row=2, col=1)
    fig.add_trace(go.Scatter(
        x=df.index, y=df["Volume_SMA_20"], name="Vol SMA 20",
        line=dict(color="blue", width=1), showlegend=False
    ), row=2, col=1)
    fig.add_vline(x=vline_x, line_dash="dash", line_color="gray", line_width=1, row=2, col=1)
    
    # === ROW 3: MACD ===
    fig.add_trace(go.Scatter(
        x=df.index, y=df["MACD"], name="MACD",
        line=dict(color="#2196f3", width=1.5), showlegend=False
    ), row=3, col=1)
    fig.add_trace(go.Scatter(
        x=df.index, y=df["MACD_Signal"], name="Signal",
        line=dict(color="#ff9800", width=1.5), showlegend=False
    ), row=3, col=1)
    # MACD Histogramm
    colors_hist = ["#26a69a" if v >= 0 else "#ef5350" for v in df["MACD_Hist"]]
    fig.add_trace(go.Bar(
        x=df.index, y=df["MACD_Hist"], name="Hist",
        marker_color=colors_hist, opacity=0.6, showlegend=False
    ), row=3, col=1)
    fig.add_hline(y=0, line_dash="dot", line_color="gray", line_width=1, row=3, col=1)
    fig.add_vline(x=vline_x, line_dash="dash", line_color="gray", line_width=1, row=3, col=1)
    
    # === ROW 4: RSI ===
    fig.add_trace(go.Scatter(
        x=df.index, y=df["RSI"], name="RSI",
        line=dict(color="#9c27b0", width=1.5), showlegend=False
    ), row=4, col=1)
    # 20/80 Lines
    fig.add_hline(y=80, line_dash="dash", line_color="#ef5350", line_width=1, row=4, col=1,
                  annotation_text="80", annotation_position="right")
    fig.add_hline(y=20, line_dash="dash", line_color="#26a69a", line_width=1, row=4, col=1,
                  annotation_text="20", annotation_position="right")
    fig.add_hline(y=50, line_dash="dot", line_color="gray", line_width=0.5, row=4, col=1)
    fig.add_vline(x=vline_x, line_dash="dash", line_color="gray", line_width=1, row=4, col=1)
    
    # === ROW 5: Stochastic ===
    fig.add_trace(go.Scatter(
        x=df.index, y=df["Stoch_K"], name="%K",
        line=dict(color="#2196f3", width=1.2), showlegend=False
    ), row=5, col=1)
    fig.add_trace(go.Scatter(
        x=df.index, y=df["Stoch_D"], name="%D",
        line=dict(color="#ff9800", width=1.2), showlegend=False
    ), row=5, col=1)
    # 20/80 Lines
    fig.add_hline(y=80, line_dash="dash", line_color="#ef5350", line_width=1, row=5, col=1,
                  annotation_text="80", annotation_position="right")
    fig.add_hline(y=20, line_dash="dash", line_color="#26a69a", line_width=1, row=5, col=1,
                  annotation_text="20", annotation_position="right")
    fig.add_vline(x=vline_x, line_dash="dash", line_color="gray", line_width=1, row=5, col=1)
    
    # Layout
    fig.update_layout(
        height=1100, xaxis_rangeslider_visible=False,
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1,
                    font=dict(size=10), bgcolor="rgba(255,255,255,0.8)"),
        margin=dict(l=20, r=20, t=40, b=20),
        dragmode="zoom" if interactive else False,
        hovermode="x unified",
        title=f"{symbol} — {period} — Candles + SMAs + MACD + RSI(20/80) + Stoch(20/80) + Vol"
    )
    
    # Y-Achsen
    fig.update_yaxes(title_text="Preis", row=1, col=1, range=[y_min, y_max],
                     showspikes=True, spikemode="across", spikesnap="cursor",
                     spikecolor="gray", spikethickness=1, spikedash="dot")
    fig.update_yaxes(title_text="Vol", row=2, col=1, range=[0, vol_max],
                     showspikes=True, spikemode="across", spikesnap="cursor",
                     spikecolor="gray", spikethickness=1, spikedash="dot")
    fig.update_yaxes(title_text="MACD", row=3, col=1,
                     showspikes=True, spikemode="across", spikesnap="cursor",
                     spikecolor="gray", spikethickness=1, spikedash="dot")
    fig.update_yaxes(title_text="RSI", row=4, col=1, range=[0, 100],
                     showspikes=True, spikemode="across", spikesnap="cursor",
                     spikecolor="gray", spikethickness=1, spikedash="dot")
    fig.update_yaxes(title_text="Stoch", row=5, col=1, range=[0, 100],
                     showspikes=True, spikemode="across", spikesnap="cursor",
                     spikecolor="gray", spikethickness=1, spikedash="dot")
    
    # X-Achse: Synchronisierter vertikaler Cursor (Spike) über ALLE Subplots
    fig.update_xaxes(
        rangeslider_visible=False, range=[x_min, x_max],
        showspikes=True, spikemode="across", spikesnap="cursor",
        spikecolor="gray", spikethickness=1, spikedash="solid",
        showline=True, linewidth=1, linecolor="lightgray"
    )
    
    # Config
    config = {
        'staticPlot': not interactive,
        'displayModeBar': interactive,
        'responsive': True,
        'scrollZoom': interactive,
        'doubleClick': 'reset' if interactive else False,
        'modeBarButtonsToAdd': ['drawline', 'drawopenpath', 'drawclosedpath', 'drawcircle', 'drawrect', 'eraseshape'] if interactive else [],
        'modeBarButtonsToRemove': ['autoScale2d', 'toggleSpikelines'] if interactive else [],
        'toImageButtonOptions': {
            'format': 'png', 'filename': f'{symbol}_{period}_chart',
            'height': 1100, 'width': 1200, 'scale': 2
        } if interactive else {}
    }
    
    # HTML mit eingebettetem Plotly.js
    html = fig.to_html(
        include_plotlyjs=True,
        config=config,
        full_html=True
    )
    
    # Meta + Reset-Button
    last_price = df["Close"].iloc[-1]
    last_date = df.index[-1].strftime("%Y-%m-%d")
    mode_text = "🔍 Interaktiv" if interactive else "📊 Statisch"
    
    safe_symbol = symbol.replace('^','').replace('.','_')
    reset_js = f"""
    <script>
    function resetChart_{safe_symbol}() {{
        var gd = document.querySelector('.plotly-graph-div');
        if (gd && gd._fullLayout) {{
            Plotly.relayout(gd, {{
                'xaxis.range': ['{x_min}', '{x_max}'],
                'yaxis.range': [{y_min}, {y_max}],
                'yaxis2.range': [0, {vol_max}],
                'dragmode': 'zoom'
            }});
        }}
    }}
    </script>
    """
    
    reset_button = f"""
    <button onclick="resetChart_{safe_symbol}()" 
            style="margin-left: 15px; padding: 8px 16px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 14px; font-weight: bold;">
        🔄 Reset Zoom
    </button>
    """ if interactive else ""
    
    meta = f"""
    <div style="font-family: Arial, sans-serif; padding: 20px; background: #f5f5f5; margin-bottom: 10px; border-radius: 8px;">
        <h2 style="margin: 0 0 10px; display: flex; align-items: center; gap: 15px;">
            {symbol} — {period} — {mode_text}
            {reset_button}
        </h2>
        <p style="margin: 5px 0;"><strong>Letzter Kurs:</strong> ${last_price:.2f} ({last_date})</p>
        <p style="margin: 5px 0;"><strong>Datenpunkte:</strong> {len(df)} Handelstage</p>
        <p style="margin: 5px 0;"><strong>Generiert:</strong> {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        <p style="margin: 5px 0;"><strong>Indikatoren:</strong> SMA 200/100/50/14/8 | MACD(12,26,9) | RSI(14, 20/80) | Stoch(14,3, 20/80) | Vol SMA 20 | Vert. Linie @ 1/8 rechts</p>
        {"<p style=\"margin: 5px 0;\"><strong>Bedienung:</strong> Mausrad=Zoom | Drag=Bereich | Doppelklick=Reset | Toolbar | 🔄 Button=Reset</p>" if interactive else ""}
    </div>
    {reset_js}
    """
    html = html.replace("<body>", f"<body>{meta}")
    
    return html

if __name__ == "__main__":
    import sys
    symbol = sys.argv[1] if len(sys.argv) > 1 else "AAPL"
    period = sys.argv[2] if len(sys.argv) > 2 else "1y"
    output = sys.argv[3] if len(sys.argv) > 3 else f"{symbol}_{period}_chart.html"
    interactive = "--static" not in sys.argv
    
    html = build_chart(symbol.upper(), period, interactive=interactive)
    with open(output, "w") as f:
        f.write(html)
    
    mode = "interaktiv (Zoom/Pan + Reset-Button)" if interactive else "statisch"
    print(f"✅ Chart gespeichert: {output} ({mode})")
    print(f"   Öffne mit: xdg-open {output}  oder doppelklicken im Dateimanager")