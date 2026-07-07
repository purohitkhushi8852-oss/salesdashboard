"""
Generates realistic synthetic sales transaction data for the Sales Dashboard.
Run once to produce data.csv (already included in the deliverable, kept here
so the teacher can see/regenerate the dataset if needed).
"""
import numpy as np
import pandas as pd

np.random.seed(42)

# ---- Master data (realistic retail/B2B catalogue) ----
regions = ["North", "South", "East", "West"]

catalogue = {
    "Electronics": {
        "products": ["Laptop", "Smartphone", "Wireless Earbuds", "Smart Watch", "Tablet"],
        "price_range": (250, 1200),
        "margin_range": (0.12, 0.25),
    },
    "Furniture": {
        "products": ["Office Chair", "Standing Desk", "Bookshelf", "Sofa", "Dining Table"],
        "price_range": (120, 900),
        "margin_range": (0.15, 0.30),
    },
    "Apparel": {
        "products": ["Running Shoes", "Denim Jacket", "Formal Shirt", "Winter Coat", "Backpack"],
        "price_range": (25, 180),
        "margin_range": (0.30, 0.50),
    },
    "Groceries": {
        "products": ["Organic Snacks Pack", "Coffee Beans 1kg", "Cooking Oil 5L", "Protein Powder", "Cereal Box"],
        "price_range": (8, 60),
        "margin_range": (0.08, 0.18),
    },
    "Office Supplies": {
        "products": ["Printer Paper (Box)", "Ink Cartridge Set", "Ergonomic Mouse", "Desk Organizer", "Whiteboard"],
        "price_range": (10, 150),
        "margin_range": (0.20, 0.35),
    },
}

# Regional demand weighting -> makes region comparison meaningful/realistic
region_weight = {"North": 1.15, "South": 0.90, "East": 1.05, "West": 0.95}
# Mild seasonality by month (index 0 = Jan) e.g. festive/holiday bump
month_seasonality = [0.85, 0.85, 0.95, 1.0, 1.0, 0.95, 0.95, 1.0, 1.05, 1.15, 1.35, 1.45]

start_date = pd.Timestamp("2024-01-01")
end_date = pd.Timestamp("2025-12-31")
all_dates = pd.date_range(start_date, end_date, freq="D")

rows = []
for date in all_dates:
    month_factor = month_seasonality[date.month - 1]
    # number of transactions that day, scaled by seasonality + weekday effect
    weekday_factor = 1.3 if date.weekday() >= 4 else 1.0
    n_transactions = np.random.poisson(lam=6 * month_factor * weekday_factor)

    for _ in range(n_transactions):
        category = np.random.choice(list(catalogue.keys()))
        info = catalogue[category]
        product = np.random.choice(info["products"])
        region = np.random.choice(regions, p=np.array(
            [region_weight[r] for r in regions]) / sum(region_weight.values()))

        unit_price = round(np.random.uniform(*info["price_range"]), 2)
        quantity = np.random.randint(1, 8)
        margin = np.random.uniform(*info["margin_range"])

        sales = round(unit_price * quantity * region_weight[region] * month_factor / 1.15, 2)
        cost = round(sales * (1 - margin), 2)
        profit = round(sales - cost, 2)

        rows.append({
            "Order_Date": date.strftime("%Y-%m-%d"),
            "Region": region,
            "Category": category,
            "Product": product,
            "Quantity": quantity,
            "Unit_Price": unit_price,
            "Sales": sales,
            "Profit": profit,
        })

df = pd.DataFrame(rows)
df.to_csv("data.csv", index=False)
print(f"Generated {len(df)} rows -> data.csv")
print(df.head())
