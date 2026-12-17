import streamlit as st
import yfinance as yf
import pandas as pd
import ta
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# Configurazione pagina
st.set_page_config(page_title="Scanner FTSE MIB & Mid Cap (30m)", layout="wide")

# Aggiornamento automatico ogni 30 minuti (30 * 60 * 1000 millisecondi)
st_autorefresh(interval=1800000, key="scanner_refresh")

st.title("📊 Scanner Tecnico Borsa Italiana (Timeframe 30 Minuti)")
st.caption(f"Ultimo aggiornamento: **{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}** — Prossimo refresh automatico tra 30 minuti.")

# Lista Titoli FTSE MIB + Principali Mid Cap (.MI)
TICKERS = {
    # FTSE MIB
    "A2A.MI": "A2A", "AMP.MI": "Amplifon", "AZM.MI": "Azimut", "BMED.MI": "Banca Mediolanum",
    "BMPS.MI": "Banca MPS", "BAMI.MI": "Banco BPM", "BPSO.MI": "Banca Pop. Sondrio",
    "BPE.MI": "BPER Banca", "BC.MI": "Brunello Cucinelli", "BZU.MI": "Buzzi",
    "CPR.MI": "Campari", "DIA.MI": "DiaSorin", "ENEL.MI": "Enel", "ENI.MI": "Eni",
    "ERG.MI": "ERG", "RACE.MI": "Ferrari", "FBK.MI": "FinecoBank", "G.MI": "Generali",
    "HER.MI": "Hera", "IP.MI": "Interpump", "ISP.MI": "Intesa Sanpaolo", "INW.MI": "INWIT",
    "IG.MI": "Italgas", "IVG.MI": "Iveco Group", "LDO.MI": "Leonardo", "MB.MI": "Mediobanca",
    "MONC.MI": "Moncler", "NEXI.MI": "Nexi", "PIRC.MI": "Pirelli", "PST.MI": "Poste Italiane",
    "PRY.MI": "Prysmian", "REC.MI": "Recordati", "SPM.MI": "Saipem", "SRG.MI": "Snam",
    "STLAM.MI": "Stellantis", "STMMI.MI": "STMicroelectronics", "TIT.MI": "Telecom Italia",
    "TEN.MI": "Tenaris", "TRN.MI": "Terna", "UCG.MI": "UniCredit", "UNI.MI": "Unipol",
    # Principali Mid Cap
    "ACE.MI": "Acea", "ANIM.MI": "Anima Holding", "ASC.MI": "Ascopiave", "AUTO.MI": "Autogrill / Avolta",
    "BGN.MI": "Banca Generali", "IF.MI": "Banca Ifis", "BSS.MI": "Biesse", "BRE.MI": "Brembo",
    "CAI.MI": "Cairo Communication", "CEM.MI": "Cementir Holding", "CE.MI": "Credito Emiliano",
    "DAN.MI": "Danieli", "DLG.MI": "De' Longhi", "ELN.MI": "El.En.", "ENAV.MI": "ENAV",
    "ETH.MI": "Eurotech", "FILA.MI": "F.I.L.A.", "FCT.MI": "Fincantieri", "GEO.MI": "Geox",
    "IGD.MI": "IGD SIIQ", "IMA.MI": "Industrie De Nora", "IREN.MI": "Iren", "ITM.MI": "Italmobiliare",
    "JUVE.MI": "Juventus FC", "LUCE.MI": "Lu-Ve", "MARR.MI": "MARR", "MAIRE.MI": "Maire",
    "MOL.MI": "Moltiply Group", "MS.MI": "MFE-MediaForEurope", "OVS.MI": "OVS", "PHN.MI": "Pharmanutra",
    "PIA.MI": "Piaggio", "RAI.MI": "Rai Way", "RCS.MI": "RCS MediaGroup", "REY.MI": "Reply",
    "SFL.MI": "Safilo Group", "SAL.MI": "Salcef Group", "SL.MI": "Sanlorenzo", "SES.MI": "Sesa",
    "SOL.MI": "SOL", "TIP.MI": "Tamburi Inv. Partners", "TGYM.MI": "Technogym", "TOD.MI": "Tod's",
    "WBD.MI": "Webuild", "ZGN.MI": "Zignago Vetro"
}

# Parametri personalizzabili nella barra laterale
st.sidebar.header("⚙️ Impostazioni Soglie")
tolleranza_sma = st.sidebar.slider("Distanza max da SMA 50/200 (%)", 0.2, 3.0, 1.0, 0.1)
rsi_iperv = st.sidebar.number_input("RSI Ipervenduto (<)", value=30)
rsi_iperc = st.sidebar.number_input("RSI Ipercomprato (>)", value=70)
stoch_iperv = st.sidebar.number_input("Stocastico Ipervenduto (<)", value=20)
stoch_iperc = st.sidebar.number_input("Stocastico Ipercomprato (>)", value=80)

if st.sidebar.button("🔄 Aggiorna Ora"):
    st.rerun()

@st.cache_data(ttl=1700)
def analizza_titoli(tol_sma, r_low, r_high, s_low, s_high):
    risultati = []
    simboli = list(TICKERS.keys())
    
    # Scarica dati a 30 minuti degli ultimi 60 giorni (necessari per calcolare la SMA 200)
    dati = yf.download(simboli, period="60d", interval="30m", group_by="ticker", progress=False, threads=True)
    
    for ticker, nome in TICKERS.items():
        try:
            df = dati[ticker].dropna()
            if len(df) < 205:
                continue
            
            close = df["Close"]
            high = df["High"]
            low = df["Low"]
            
            # Calcolo Indicatori
            sma50 = ta.trend.sma_indicator(close, window=50).iloc[-1]
            sma200 = ta.trend.sma_indicator(close, window=200).iloc[-1]
            rsi = ta.momentum.rsi(close, window=14).iloc[-1]
            stoch_k = ta.momentum.stoch(high, low, close, window=14, smooth_window=3).iloc[-1]
            
            prezzo = close.iloc[-1]
            dist_50 = ((prezzo - sma50) / sma50) * 100
            dist_200 = ((prezzo - sma200) / sma200) * 100
            
            segnali = []
            
            # Controllo Medie Mobili
            if abs(dist_50) <= tol_sma:
                segnali.append(f"🎯 Vicino SMA 50 ({dist_50:+.2f}%)")
            if abs(dist_200) <= tol_sma:
                segnali.append(f"🎯 Vicino SMA 200 ({dist_200:+.2f}%)")
                
            # Controllo RSI
            if rsi <= r_low:
                segnali.append(f"🟢 RSI Ipervenduto ({rsi:.1f})")
            elif rsi >= r_high:
                segnali.append(f"🔴 RSI Ipercomprato ({rsi:.1f})")
                
            # Controllo Stocastico
            if stoch_k <= s_low:
                segnali.append(f"🟢 Stoch Ipervenduto ({stoch_k:.1f})")
            elif stoch_k >= s_high:
                segnali.append(f"🔴 Stoch Ipercomprato ({stoch_k:.1f})")
                
            if segnali:
                risultati.append({
                    "Titolo": nome,
                    "Ticker": ticker,
                    "Prezzo (€)": round(prezzo, 3),
                    "Segnali Attivi": " | ".join(segnali),
                    "RSI (14)": round(rsi, 1),
                    "Stoch %K": round(stoch_k, 1),
                    "Dist. SMA 50": f"{dist_50:+.2f}%",
                    "Dist. SMA 200": f"{dist_200:+.2f}%"
                })
        except Exception:
            continue
            
    return pd.DataFrame(risultati)

with st.spinner("Scansione dei titoli FTSE MIB e Mid Cap in corso..."):
    df_risultati = analizza_titoli(tolleranza_sma, rsi_iperv, rsi_iperc, stoch_iperv, stoch_iperc)

if not df_risultati.empty:
    st.success(f"Trovati **{len(df_risultati)} titoli** che rispettano almeno una condizione:")
    st.dataframe(df_risultati, use_container_width=True, hide_index=True)
else:
    st.info("Nessun titolo soddisfa le condizioni selezionate in questo momento.")
