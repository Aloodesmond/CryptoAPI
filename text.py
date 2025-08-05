import streamlit as st
import pandas as pd
import requests

# ------------------------------
# Fetch Unstructured News Data
# ------------------------------
@st.cache_data(show_spinner=False)
def fetch_news():
    url = "https://min-api.cryptocompare.com/data/v2/news/?lang=EN"
    headers = {
        "User-Agent": "Mozilla/5.0"  # Optional: Helps avoid blocking
    }
    response = requests.get(url, headers=headers)
    data = response.json()
    
    if data.get("Data"):
        news_df = pd.DataFrame(data["Data"])
        news_df["published_on"] = pd.to_datetime(news_df["published_on"], unit="s")
        
        # Filter retained, but CryptoCompare doesn't provide old news (2020)
        news_df = news_df[news_df["published_on"].dt.year >= 2020]

        return news_df[["published_on", "title", "body", "source", "categories", "url"]]
    else:
        st.warning("No news data available or exceeded free tier limit.")
        return pd.DataFrame()

# ------------------------------
# Display News
# ------------------------------
show_news = True  # Set this from your sidebar or UI controls
if show_news:
    st.subheader("📰 Unstructured News Data (from available recent data)")
    news_df = fetch_news()
    if not news_df.empty:
        st.dataframe(news_df)
    else:
        st.info("No news available to display at this time.")

# ------------------------------
# Footer
# ------------------------------
st.markdown("---")
