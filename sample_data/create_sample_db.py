"""
Generates synthetic enterprise multimodal data:
1. Relational Database (enterprise_sales.db): sales_transactions, customer_accounts, product_catalog tables.
2. PDF / Text Documents: Q3_Financial_Performance_Report.txt, Supply_Chain_Policy.txt.
3. Structured Data CSV: q3_regional_revenue.csv.
"""

import os
import sqlite3
import pandas as pd
import numpy as np

DATA_DIR = os.path.dirname(os.path.abspath(__file__))

def create_sample_database():
    db_path = os.path.join(DATA_DIR, "enterprise_sales.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Table 1: Sales Transactions
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales_transactions (
        tx_id TEXT PRIMARY KEY,
        transaction_date TEXT,
        region TEXT,
        product_category TEXT,
        revenue REAL,
        units_sold INTEGER,
        customer_id TEXT
    );
    """)

    # Table 2: Customer Accounts
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customer_accounts (
        customer_id TEXT PRIMARY KEY,
        customer_name TEXT,
        account_tier TEXT,
        region TEXT,
        contract_annual_value REAL,
        churn_risk_score REAL
    );
    """)

    # Table 3: Product Catalog
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS product_catalog (
        product_id TEXT PRIMARY KEY,
        product_name TEXT,
        category TEXT,
        unit_price REAL,
        margin_percent REAL
    );
    """)

    # Insert sample sales data
    np.random.seed(42)
    categories = ["Cloud Infrastructure", "Cybersecurity", "Analytics AI", "Hardware", "Consulting"]
    regions = ["North America", "Europe", "Asia-Pacific", "Latin America"]
    
    tx_records = []
    for i in range(1, 201):
        tx_records.append((
            f"TX_2026_{i:04d}",
            f"2026-0${np.random.randint(1, 4):01d}-${np.random.randint(1, 28):02d}",
            np.random.choice(regions),
            np.random.choice(categories),
            round(float(np.random.uniform(5000, 150000)), 2),
            int(np.random.randint(1, 50)),
            f"CUST_{np.random.randint(101, 125):03d}"
        ))

    cursor.executemany("""
    INSERT OR REPLACE INTO sales_transactions VALUES (?, ?, ?, ?, ?, ?, ?);
    """, tx_records)

    # Insert sample customers
    tiers = ["Enterprise Platinum", "Gold Partner", "Standard SMB"]
    cust_records = []
    for c_id in range(101, 125):
        cust_records.append((
            f"CUST_{c_id:03d}",
            f"Acme Corp Sub-{c_id}",
            np.random.choice(tiers),
            np.random.choice(regions),
            round(float(np.random.uniform(50000, 1200000)), 2),
            round(float(np.random.uniform(0.02, 0.45)), 4)
        ))

    cursor.executemany("""
    INSERT OR REPLACE INTO customer_accounts VALUES (?, ?, ?, ?, ?, ?);
    """, cust_records)

    conn.commit()
    conn.close()
    print(f"✅ Created SQLite sample database at {db_path}")

def create_sample_documents():
    # 1. Text / Financial PDF substitute report
    doc_path = os.path.join(DATA_DIR, "Q3_Financial_Performance_Report.txt")
    with open(doc_path, "w") as f:
        f.write("""
================================================================================
EXECUTIVE SUMMARY: Q3 ENTERPRISE FINANCIAL PERFORMANCE & RAG INSIGHTS
Report Date: October 15, 2026 | Prepared by: Strategic Finance & AI Advisory
================================================================================

1. FINANCIAL OVERVIEW
During Q3 2026, Enterprise gross revenue reached $48.2 Million, representing a 14.5% year-over-year growth.
The Cloud Infrastructure division contributed $21.4 Million (44.4% of total revenue), driven by high demand for GPU clusters.
Cybersecurity operations generated $12.8 Million, while Analytics & AI platforms contributed $8.5 Million.

2. REGIONAL PERFORMANCE HIGHLIGHTS
- North America remains our largest market, accounting for 52% of total Q3 revenue ($25.06 Million).
- Europe grew at 18.2% YoY, producing $14.1 Million in Q3 revenue.
- Asia-Pacific recorded $6.8 Million, with notable expansion in Singapore and Tokyo hubs.
- Latin America contributed $2.24 Million with a operating margin of 31.5%.

3. CORPORATE RISK & CHURN POLICIES
- Any Enterprise account with a churn risk score exceeding 0.35 must be reviewed by the Executive Retention Committee.
- Standard payment terms are Net-30 for Platinum Tier clients and Net-15 for SMB clients.
- Minimum contract commitment for Enterprise Platinum tier is $500,000 annually.

4. CHART 1: Q3 REVENUE DISTRIBUTION BY PRODUCT LINE
- Cloud Infrastructure: $21.4M (44.4%)
- Cybersecurity: $12.8M (26.6%)
- Analytics AI: $8.5M (17.6%)
- Hardware & Edge: $5.5M (11.4%)
""")
    print(f"✅ Created text document at {doc_path}")

    # 2. Regional revenue CSV table
    csv_path = os.path.join(DATA_DIR, "q3_regional_revenue.csv")
    df_csv = pd.DataFrame([
        {"Region": "North America", "Q3_Revenue_USD": 25060000, "Growth_YoY": "12.4%", "Target_Met": "YES"},
        {"Region": "Europe", "Q3_Revenue_USD": 14100000, "Growth_YoY": "18.2%", "Target_Met": "YES"},
        {"Region": "Asia-Pacific", "Q3_Revenue_USD": 6800000, "Growth_YoY": "22.1%", "Target_Met": "YES"},
        {"Region": "Latin America", "Q3_Revenue_USD": 2240000, "Growth_YoY": "8.5%", "Target_Met": "NO"}
    ])
    df_csv.to_csv(csv_path, index=False)
    print(f"✅ Created CSV table at {csv_path}")

if __name__ == "__main__":
    create_sample_database()
    create_sample_documents()
