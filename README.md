# Stock Dashboard - SPY & QQQ Tracker

A beautiful, real-time stock dashboard that displays SPY and QQQ prices, charts, and news.

## Features

✅ Real-time stock data from Alpha Vantage API  
✅ Interactive price charts  
✅ Daily news summaries  
✅ Auto-refresh every 5 minutes  
✅ Responsive design (works on mobile)  
✅ Dark mode UI  

## Deployment on Render

### Step 1: Get Alpha Vantage API Key
1. Go to: https://www.alphavantage.co/support/#api-key
2. Sign up for a free API key
3. Copy your key

### Step 2: Deploy to Render
1. Push this code to GitHub
2. Go to https://render.com and create a new Web Service
3. Connect your GitHub repo
4. Set environment variable:
   - `ALPHA_VANTAGE_API_KEY`: your_api_key_here
5. Deploy!

### Or use Render Blueprint (easier)
1. Push to GitHub
2. Click this button: [![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)
3. Add your API key when prompted

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set your API key
export ALPHA_VANTAGE_API_KEY=your_key_here

# Run locally
python app.py
```

Open http://localhost:5001 in your browser.

## API Endpoints

- `GET /` - Main dashboard
- `GET /api/stocks` - JSON data for SPY and QQQ
- `GET /api/news/<symbol>` - News for specific stock

## Tech Stack

- Flask (Python web framework)
- Alpha Vantage API (stock data)
- Chart.js (charts)
- Render (hosting)

---

**Note:** Alpha Vantage free tier has rate limits (5 API calls per minute, 500 per day). The app caches data and auto-refreshes every 5 minutes to stay within limits.
# stock-dashboard
