import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# ------------------------------
# Configurations
# ------------------------------
st.set_page_config(page_title="CryptoCompare Data Viewer", layout="wide")
API_KEY = "c968bd08bb6fc6c60417e0a86db75618943a06c98092c3a5159714f05957fdd3"

headers = {
    "authorization": f"Apikey {API_KEY}"
}

# ------------------------------
# Sidebar Inputs
# ------------------------------
st.sidebar.title("🔐 API Configuration")
symbol = st.sidebar.text_input("Enter Crypto Symbol (e.g., BTC, ETH):", "BTC")
currency = st.sidebar.selectbox("Currency (to compare against)", ["USD", "EUR", "USDT"], index=0)
limit = st.sidebar.slider("Number of data points", 10, 2000, 365)
show_news = st.sidebar.checkbox("Show Latest News from 2020", value=True)

st.title("📊 Cryptocurrency Data Viewer")
st.write(f"Showing data for **{symbol.upper()}** from 2020 onwards.")

# ------------------------------
# Fetch Structured Data
# ------------------------------
@st.cache_data(show_spinner=False)
def fetch_structured_data(symbol, currency, limit):
    url = f"https://min-api.cryptocompare.com/data/v2/histoday"
    params = {
        "fsym": symbol.upper(),
        "tsym": currency,
        "limit": limit,
        "toTs": int(datetime.now().timestamp()),
        "api_key": API_KEY
    }
    response = requests.get(url, headers=headers, params=params)
    data = response.json()
    if data["Response"] == "Success":
        df = pd.DataFrame(data["Data"]["Data"])
        df["time"] = pd.to_datetime(df["time"], unit="s")
        df = df.rename(columns={"volumefrom": "volume_from", "volumeto": "volume_to"})
        df["symbol"] = symbol.upper()
        return df
    else:
        st.error(f"Failed to fetch structured data: {data.get('Message', 'Unknown error')}")
        return pd.DataFrame()

structured_df = fetch_structured_data(symbol, currency, limit)
st.subheader("📈 Structured Data (OHLC + Volume + Symbol)")
st.dataframe(structured_df)

# ------------------------------
# Fetch Unstructured News Data
# ------------------------------
@st.cache_data(show_spinner=False)
def fetch_news():
    url = "https://min-api.cryptocompare.com/data/v2/news/?lang=EN"
    response = requests.get(url, headers=headers)
    data = response.json()
    if data.get("Data"):
        news_df = pd.DataFrame(data["Data"])
        news_df["published_on"] = pd.to_datetime(news_df["published_on"], unit="s")
        news_df = news_df[news_df["published_on"].dt.year >= 2020]
        return news_df[["published_on", "title", "body", "source", "categories", "url"]]
    else:
        st.warning("No news data available or exceeded free tier limit.")
        return pd.DataFrame()

if show_news:
    st.subheader("📰 Unstructured News Data (from 2020)")
    news_df = fetch_news()
    st.dataframe(news_df)

# ------------------------------
# Footer
# ------------------------------
st.markdown("---")
