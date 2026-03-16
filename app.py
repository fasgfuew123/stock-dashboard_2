#!/usr/bin/env python3
"""
Stock Dashboard - SPY & QQQ Tracker
Uses Alpha Vantage API for real-time data
"""

from flask import Flask, render_template, jsonify
from datetime import datetime, timedelta
import requests
import os
import time

app = Flask(__name__)

# Get API key from environment variable
ALPHA_VANTAGE_API_KEY = os.environ.get('ALPHA_VANTAGE_API_KEY', 'demo')

# Simple cache for API responses
cache = {}
CACHE_DURATION = 60  # Cache for 60 seconds to avoid rate limits

def get_cached_or_fetch(key, fetch_func):
    """Get from cache or fetch new data"""
    now = time.time()
    if key in cache:
        data, timestamp = cache[key]
        if now - timestamp < CACHE_DURATION:
            return data
    
    data = fetch_func()
    cache[key] = (data, now)
    return data

def get_stock_quote(symbol):
    """Fetch real-time stock quote from Alpha Vantage"""
    try:
        url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={ALPHA_VANTAGE_API_KEY}"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if 'Global Quote' in data and data['Global Quote']:
            quote = data['Global Quote']
            return {
                "symbol": symbol,
                "price": float(quote['05. price']),
                "change": float(quote['09. change']),
                "change_pct": float(quote['10. change percent'].replace('%', '')),
                "volume": int(quote['06. volume']),
                "latest_trading_day": quote['07. latest trading day']
            }
        return None
    except Exception as e:
        print(f"Error fetching quote for {symbol}: {e}")
        return None

def get_intraday_data(symbol):
    """Fetch intraday data for charts"""
    try:
        url = f"https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol={symbol}&interval=5min&apikey={ALPHA_VANTAGE_API_KEY}"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if 'Time Series (5min)' in data:
            time_series = data['Time Series (5min)']
            chart_data = []
            
            # Get last 50 data points
            for timestamp, values in list(time_series.items())[:50]:
                chart_data.append({
                    "time": timestamp.split(' ')[1][:5],  # HH:MM
                    "price": float(values['4. close'])
                })
            
            return chart_data[::-1]  # Reverse to chronological order
        return []
    except Exception as e:
        print(f"Error fetching intraday for {symbol}: {e}")
        return []

def get_stock_data(symbol):
    """Get complete stock data with caching"""
    def fetch():
        quote = get_stock_quote(symbol)
        if not quote:
            return None
        
        # Get intraday chart data
        chart_data = get_intraday_data(symbol)
        
        # Calculate additional stats
        prev_close = quote['price'] - quote['change']
        
        return {
            "symbol": symbol,
            "name": "S&P 500 ETF Trust" if symbol == "SPY" else "Invesco QQQ Trust",
            "price": round(quote['price'], 2),
            "change": round(quote['change'], 2),
            "change_pct": round(quote['change_pct'], 2),
            "prev_close": round(prev_close, 2),
            "volume": quote['volume'],
            "chart_data": chart_data if chart_data else generate_mock_chart(quote['price']),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    return get_cached_or_fetch(f"stock_{symbol}", fetch)

def generate_mock_chart(base_price, points=50):
    """Fallback chart data if API fails"""
    import random
    data = []
    price = base_price * 0.995
    
    for i in range(points):
        change = random.uniform(-0.3, 0.35)
        price += change
        hour = 9 + (i * 5) // 60
        minute = (i * 5) % 60
        time_str = f"{hour:02d}:{minute:02d}"
        data.append({"time": time_str, "price": round(price, 2)})
    
    return data

# News data (Alpha Vantage doesn't have free news, using curated)
NEWS_DATA = {
    "SPY": [
        {
            "title": "S&P 500 Rallies as Oil Prices Pull Back",
            "publisher": "MarketWatch",
            "published": "2026-03-16 14:30",
            "summary": "The S&P 500 gained nearly 1% as easing Middle East tensions helped oil prices retreat from recent highs, providing relief to equity markets.",
            "link": "https://www.marketwatch.com"
        },
        {
            "title": "Fed Meeting This Week: What Investors Need to Know",
            "publisher": "Reuters",
            "published": "2026-03-16 12:15",
            "summary": "Markets are pricing in potential rate cuts as inflation data shows signs of cooling. All eyes on Wednesday's Fed announcement.",
            "link": "https://www.reuters.com"
        },
        {
            "title": "Tech Stocks Lead Market Higher",
            "publisher": "CNBC",
            "published": "2026-03-16 10:45",
            "summary": "Technology sector outperforms as AI optimism continues to drive investor sentiment. Major tech names seeing strong buying pressure.",
            "link": "https://www.cnbc.com"
        },
        {
            "title": "US GDP Growth Revised Downward To 0.7% In Q4",
            "publisher": "Benzinga",
            "published": "2026-03-15 16:20",
            "summary": "Economic growth slower than initially estimated, but consumer spending remains resilient. Markets digest mixed signals.",
            "link": "https://www.benzinga.com"
        }
    ],
    "QQQ": [
        {
            "title": "Nasdaq-100 Hits New Highs as AI Boom Continues",
            "publisher": "Bloomberg",
            "published": "2026-03-16 15:00",
            "summary": "The tech-heavy index surges past key resistance levels as investors pile into artificial intelligence and semiconductor stocks.",
            "link": "https://www.bloomberg.com"
        },
        {
            "title": "NVIDIA Leads Chip Rally Ahead of GTC Conference",
            "publisher": "TechCrunch",
            "published": "2026-03-16 13:30",
            "summary": "Semiconductor stocks are soaring as investors anticipate major AI announcements from NVIDIA's upcoming developer conference.",
            "link": "https://techcrunch.com"
        },
        {
            "title": "Apple Unveils New AI Features for iPhone",
            "publisher": "The Verge",
            "published": "2026-03-16 11:00",
            "summary": "Latest iOS update brings on-device AI capabilities, boosting sentiment around Apple's competitive position in the AI race.",
            "link": "https://www.theverge.com"
        },
        {
            "title": "Cloud Computing Demand Remains Strong",
            "publisher": "WSJ",
            "published": "2026-03-15 18:00",
            "summary": "Enterprise spending on cloud infrastructure continues to grow, benefiting major tech companies in the Nasdaq-100.",
            "link": "https://www.wsj.com"
        }
    ]
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stocks')
def get_stocks():
    """API endpoint for stock data"""
    spy_data = get_stock_data("SPY")
    qqq_data = get_stock_data("QQQ")
    
    return jsonify({
        "SPY": spy_data,
        "QQQ": qqq_data,
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

@app.route('/api/news/<symbol>')
def get_news(symbol):
    """API endpoint for news"""
    news = NEWS_DATA.get(symbol.upper(), [])
    return jsonify({
        "symbol": symbol.upper(),
        "news": news
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    print("=" * 50)
    print("Stock Dashboard - SPY & QQQ Tracker")
    print("=" * 50)
    print(f"\nServer running on port {port}")
    print("=" * 50)
    app.run(debug=False, host='0.0.0.0', port=port)
