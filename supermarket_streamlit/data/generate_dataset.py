# data/generate_dataset.py
"""
Generate realistic supermarket dataset for demos and ML.
Produces:
 - data/products.csv      (product master)
 - data/invoices.csv      (invoice-level totals)
 - data/transactions.csv  (one row per line-item)
Configure NUM_INVOICES below (default tuned to produce ~5000 invoices).
"""

import os
import random
import csv
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

# ---------- CONFIG ----------
NUM_PRODUCTS = 120
NUM_INVOICES = 5000        # <-- you asked for 5,000 invoices; adjust if needed
START_DATE = "2024-01-01"
OUT_DIR = os.path.dirname(__file__) or "."
PRODUCTS_CSV = os.path.join(OUT_DIR, "products.csv")
INVOICES_CSV = os.path.join(OUT_DIR, "invoices.csv")
TRANSACTIONS_CSV = os.path.join(OUT_DIR, "transactions.csv")
RANDOM_SEED = 42

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

# ---------- HELPERS ----------
def random_product_name(idx):
    adjectives = ["Fresh","Pure","Golden","Prime","Daily","Happy","Tasty","Natural","Bright","Smart"]
    nouns = ["Mango","Rice","Milk","Toothpaste","Soap","Chocolate","Tea","Coffee","Biscuits","Juice",
             "Sugar","Salt","Oil","Paneer","Butter","Cereal","Powder","Shampoo","Chips","Biscuit"]
    units = ["Pack","Box","Kg","L","Bar","Piece","Bottle"]
    return f"{random.choice(adjectives)} {random.choice(nouns)} {random.choice(units)} {idx}"

def categories_pool():
    return ['Groceries','Snacks','Beverages','Household','Dairy','Personal Care','Stationery','Frozen','Bakery']

# ---------- GENERATE PRODUCTS ----------
def generate_products(n=NUM_PRODUCTS):
    cats = categories_pool()
    products = []
    for i in range(1, n+1):
        prod = {
            "product_id": i,
            "code": f"P{i+1000}",
            "name": random_product_name(i),
            "category": random.choice(cats),
            "price": round(float(np.round(np.random.uniform(20.0, 1200.0), 2)), 2),
            "stock": int(np.random.randint(20, 500))
        }
        products.append(prod)
    return pd.DataFrame(products)

# ---------- GENERATE INVOICES & LINE ITEMS ----------
def generate_invoices_and_lineitems(products_df, n_invoices=NUM_INVOICES, start_date=START_DATE):
    invoices = []
    lineitems = []
    start = datetime.fromisoformat(start_date)
    prod_ids = products_df['product_id'].tolist()

    for inv_id in range(1, n_invoices + 1):
        # invoice date spread across a year or ~12 months. Add some seasonal bias.
        rand_days = int(np.clip(np.random.normal(loc=180, scale=100), 0, 364))
        inv_date = (start + timedelta(days=rand_days)).date().isoformat()

        # number of distinct items in invoice: skewed small
        n_items = int(np.random.choice([1,2,3,4,5,6], p=[0.12,0.28,0.30,0.18,0.08,0.04]))
        chosen = random.sample(prod_ids, k=n_items)

        subtotal = 0.0
        items = []
        for pid in chosen:
            prod_row = products_df.loc[products_df['product_id'] == pid].iloc[0]
            # quantity: typical 1-4, but occasionally larger (household)
            qty = int(np.random.choice([1,1,1,2,2,3,4,5], p=[0.25,0.2,0.2,0.15,0.08,0.06,0.04,0.02]))
            price = float(prod_row['price'])
            line_total = round(price * qty, 2)
            subtotal += line_total
            items.append({
                "invoice_id": inv_id,
                "date": inv_date,
                "product_id": int(pid),
                "product_name": prod_row['name'],
                "category": prod_row['category'],
                "qty": qty,
                "price": price,
                "line_total": line_total,
                # add a pseudo-customer id for segmentation
                "customer_id": int(np.random.randint(1, 1500))
            })

        # small discount sometimes
        discount = 0.0
        if random.random() < 0.08:
            discount = round(subtotal * random.choice([0.05, 0.07, 0.10]), 2)

        gst = round((subtotal - discount) * 0.18, 2)
        total = round(subtotal - discount + gst, 2)

        invoices.append({
            "invoice_id": inv_id,
            "date": inv_date,
            "subtotal": round(subtotal, 2),
            "discount": discount,
            "tax": gst,
            "total": total
        })

        # append items
        lineitems.extend(items)

    invoices_df = pd.DataFrame(invoices)
    lineitems_df = pd.DataFrame(lineitems)
    return invoices_df, lineitems_df

# ---------- MAIN ----------
def main():
    print("Generating products...")
    products_df = generate_products(NUM_PRODUCTS)
    os.makedirs(OUT_DIR, exist_ok=True)
    products_df.to_csv(PRODUCTS_CSV, index=False)
    print(f"Saved products -> {PRODUCTS_CSV} (rows: {len(products_df)})")

    print(f"Generating {NUM_INVOICES} invoices and line-items...")
    inv_df, li_df = generate_invoices_and_lineitems(products_df, NUM_INVOICES, START_DATE)
    inv_df.to_csv(INVOICES_CSV, index=False)
    li_df.to_csv(TRANSACTIONS_CSV, index=False)
    print(f"Saved invoices -> {INVOICES_CSV} (rows: {len(inv_df)})")
    print(f"Saved transactions -> {TRANSACTIONS_CSV} (rows: {len(li_df)})")

    # quick sanity checks
    print("Sample invoices:")
    print(inv_df.head().to_string(index=False))
    print("Sample transactions:")
    print(li_df.head().to_string(index=False))

if __name__ == "__main__":
    main()
