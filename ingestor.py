import yfinance as yf
import requests
from bs4 import BeautifulSoup
from fpdf import FPDF
from datetime import datetime

# --- CONFIGURATION ---
# The Nifty 50 Tickers (NSE format: SYMBOL.NS)
NIFTY_50 = [
    "ADANIENT.NS", "ADANIPORTS.NS", "APOLLOHOSP.NS", "ASIANPAINT.NS", "AXISBANK.NS", 
    "BAJAJ-AUTO.NS", "BAJFINANCE.NS", "BAJAJFINSV.NS", "BPCL.NS", "BHARTIARTL.NS", 
    "BRITANNIA.NS", "CIPLA.NS", "COALINDIA.NS", "DIVISLAB.NS", "DRREDDY.NS", 
    "EICHERMOT.NS", "GRASIM.NS", "HCLTECH.NS", "HDFCBANK.NS", "HDFCLIFE.NS", 
    "HEROMOTOCO.NS", "HINDALCO.NS", "HINDUNILVR.NS", "ICICIBANK.NS", "ITC.NS", 
    "INDUSINDBK.NS", "INFY.NS", "JSWSTEEL.NS", "KOTAKBANK.NS", "LT.NS", 
    "M&M.NS", "MARUTI.NS", "NTPC.NS", "NESTLEIND.NS", "ONGC.NS", 
    "POWERGRID.NS", "RELIANCE.NS", "SBILIFE.NS", "SBIN.NS", "SUNPHARMA.NS", 
    "TCS.NS", "TATACONSUM.NS", "TATAMOTORS.NS", "TATASTEEL.NS", "TECHM.NS", 
    "TITAN.NS", "UPL.NS", "ULTRACEMCO.NS", "WIPRO.NS"
]

NEWS_SOURCES = {
    "MoneyControl": "https://www.moneycontrol.com/news/business/stocks/",
    "EconomicTimes": "https://economictimes.indiatimes.com/markets/stocks/news",
    "NSE_Announcements": "https://www.nseindia.com/notices"
}

SEED_PDF_PATH = "MiroFish/seed/Indian_Market_Seed.pdf"

def get_market_data():
    """Fetches real-time LTP for the Nifty 50"""
    print("Fetching Market Prices...")
    data = yf.download(tickers=NIFTY_50, period="1d", interval="1m", group_by='ticker')
    summary = []
    for ticker in NIFTY_50:
        try:
            ltp = data[ticker]['Close'].iloc[-1]
            change = ((ltp - data[ticker]['Open'].iloc[0]) / data[ticker]['Open'].iloc[0]) * 100
            summary.append(f"{ticker}: ₹{ltp:.2f} ({change:+.2f}%)")
        except:
            continue
    return summary

def get_multi_source_news():
    """Aggregates news from multiple Indian financial outlets"""
    print("Scraping Multi-Source News...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    all_headlines = []
    
    for source, url in NEWS_SOURCES.items():
        try:
            res = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(res.text, 'html.parser')
            # Extract headlines based on site structure
            if "moneycontrol" in url:
                tags = soup.find_all('h2')[:10]
            else:
                tags = soup.find_all('h3')[:10]
            
            for t in tags:
                headline = t.text.strip()
                if len(headline) > 20: # Filter out short noise
                    all_headlines.append(f"[{source}] {headline}")
        except Exception as e:
            print(f"Error fetching {source}: {e}")
            
    return list(set(all_headlines)) # Remove duplicates

def update_seed_file(prices, news):
    """Updates the MiroFish Seed PDF with the latest intelligence"""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="INDIAN MARKET REAL-TIME INTELLIGENCE", ln=True, align='C')
    pdf.set_font("Arial", size=10)
    pdf.cell(200, 10, txt=f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align='C')
    
    pdf.ln(10)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "1. Price Action (Nifty 50 Highlights)", ln=True)
    pdf.set_font("Arial", size=9)
    # Filter for significant movers to keep the graph focused
    movers = [p for p in prices if "%)" in p and abs(float(p.split('(')[1].split('%')[0])) > 0.5]
    for p in movers:
        pdf.multi_cell(0, 7, txt=p)

    pdf.ln(5)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "2. Sentiment & News Stream", ln=True)
    pdf.set_font("Arial", size=9)
    for n in news:
        pdf.multi_cell(0, 7, txt=n)
    
    pdf.output(SEED_PDF_PATH)
    print(f"Success: Seed updated at {SEED_PDF_PATH}")
    
import subprocess

def trigger_mirofish_ingest():
    """Tells MiroFish to rebuild the Graph from the new PDF"""
    print("Rebuilding Knowledge Graph...")
    # This command depends on how MiroFish handles cli ingestion
    # Usually it is a python script in the backend
    try:
        subprocess.run(["python", "backend/main.py", "--ingest", SEED_PDF_PATH], check=True)
        print("GraphRAG Successfully Updated with Latest Indian Market Data.")
    except Exception as e:
        print(f"Manual ingest trigger failed: {e}")

if __name__ == "__main__":
    prices = get_market_data()
    news = get_multi_source_news()
    update_seed_file(prices, news)
    
    
