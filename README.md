# 📊 Sales Performance Dashboard

An interactive sales & profitability dashboard built with **Streamlit** and **Plotly**.
Designed as a lightweight, presentation-ready BI tool — the kind of internal dashboard a
small/medium business would use to track revenue, margins, and demand patterns without
paying for Tableau/Power BI licenses.

## What it shows
| Section | Insight it gives the business |
|---|---|
| KPI cards | Total Revenue, Total Profit, Profit Margin %, Orders, Avg Order Value |
| Sales by Region | Where demand is strongest — helps allocate sales reps / marketing spend |
| Sales by Category | Which product lines drive revenue — helps with inventory planning |
| Monthly Trend | Revenue vs Profit over time — spot seasonality, growth, or margin erosion |
| Top 10 Products | Best sellers — helps decide what to restock or promote |
| Filters (sidebar) | Date range, Region, Category — slice the whole dashboard instantly |
| Raw data + CSV export | Lets a manager download exactly the slice they filtered |

## Project structure
```
Dashboard/
|-- app.py             # the Streamlit app (single file, ~150 lines)
|-- data.csv            # sample dataset (2024-2025 synthetic transactions)
|-- generate_data.py    # optional: script used to (re)generate data.csv
|-- requirements.txt
|-- README.md
```

## Run it locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
Then open the URL Streamlit prints (usually `http://localhost:8501`).

live link https://salesdashboard-chk8yfujo77qeuujyg97yn.streamlit.app/

## Deploy it online (free, one click)
> Note: **GitHub Pages cannot host Streamlit apps** — GitHub Pages only serves static
> HTML/CSS/JS, and Streamlit needs a running Python server. The equivalent one-click,
> zero-cost host for Streamlit is **Streamlit Community Cloud**, made by the same team.

1. Push this `Dashboard/` folder to a public GitHub repository.
2. Go to **[share.streamlit.io](https://share.streamlit.io)** and sign in with GitHub.
3. Click **"New app"** → select your repo/branch → set the main file path to `app.py`.
4. Click **Deploy**. Done — you get a public URL to share with your teacher/class.

(Alternative hosts that work the same way: Render, Railway, Hugging Face Spaces.)

## Using your own data
Replace `data.csv` with your own file, keeping these columns:
`Order_Date, Region, Category, Product, Quantity, Unit_Price, Sales, Profit`
No code changes needed — the dashboard recalculates everything automatically.

## Tech stack
- **Streamlit** — UI framework & app server
- **Pandas** — data loading, filtering, aggregation
- **Plotly Express** — interactive charts (bar, pie, line)
- **NumPy** — used in `generate_data.py` to synthesize realistic data
