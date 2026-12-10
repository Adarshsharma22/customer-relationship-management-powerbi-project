"""
Generate synthetic Indian CRM single-table sales dataset (customer_sales).

Requirements enforced:
  - All 28 Indian states and 8 Union Territories (36 total).
  - Exactly 20 unique customers per state/UT -> 720 unique customers total.
  - 1,800 realistic sales transactions (within 1,500-2,000 target), with
    multiple purchases per customer.
  - Fictional Indian names and synthetic data only.
  - Consistent 5-region mapping (North, South, East, West, Central).
  - Domestic and Export transactions (INR equivalent for exports).
  - Exact derived fields: profit = revenue - cost; year, quarter, month from date.
  - Output: data/raw/customer_sales_raw.csv
"""

from __future__ import annotations

import csv
import os
import random
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

SEED = int(os.getenv("CRM_RANDOM_SEED", "42"))
RAW_OUTPUT = BASE_DIR / "data" / "raw" / "customer_sales_raw.csv"

# Complete mapping of all 28 States and 8 Union Territories to the 5 regions
# Note: The 7 Northeast states and Andaman & Nicobar Islands are assigned to 'East'.
STATE_TO_REGION: dict[str, str] = {
    # North (10)
    "Delhi": "North",
    "Punjab": "North",
    "Haryana": "North",
    "Himachal Pradesh": "North",
    "Uttarakhand": "North",
    "Uttar Pradesh": "North",
    "Rajasthan": "North",
    "Chandigarh": "North",
    "Jammu and Kashmir": "North",
    "Ladakh": "North",
    # South (7)
    "Tamil Nadu": "South",
    "Kerala": "South",
    "Karnataka": "South",
    "Andhra Pradesh": "South",
    "Telangana": "South",
    "Puducherry": "South",
    "Lakshadweep": "South",
    # East (5 core + 7 Northeast states + Andaman and Nicobar Islands = 13)
    "West Bengal": "East",
    "Bihar": "East",
    "Jharkhand": "East",
    "Odisha": "East",
    "Sikkim": "East",
    "Assam": "East",
    "Arunachal Pradesh": "East",
    "Manipur": "East",
    "Meghalaya": "East",
    "Mizoram": "East",
    "Nagaland": "East",
    "Tripura": "East",
    "Andaman and Nicobar Islands": "East",
    # West (4)
    "Maharashtra": "West",
    "Gujarat": "West",
    "Goa": "West",
    "Dadra and Nagar Haveli and Daman and Diu": "West",
    # Central (2)
    "Madhya Pradesh": "Central",
    "Chhattisgarh": "Central",
}

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Reyansh", "Ishaan", "Rohan",
    "Karthik", "Siddharth", "Rahul", "Vikram", "Nikhil", "Pranav", "Varun", "Kunal",
    "Harsh", "Dev", "Yash", "Manish", "Ankit", "Gaurav", "Deepak", "Abhishek",
    "Kabir", "Dhruv", "Parth", "Tejas", "Imran", "Farhan", "Gurpreet", "Harpreet",
    "Aadhya", "Ananya", "Diya", "Saanvi", "Anika", "Navya", "Myra", "Aarohi",
    "Priya", "Neha", "Pooja", "Sneha", "Kavya", "Divya", "Shruti", "Nandini",
    "Meera", "Riya", "Anjali", "Swati", "Preeti", "Bhavna", "Tanvi", "Ishita",
    "Sakshi", "Aditi", "Radhika", "Shreya", "Simran", "Ayesha", "Zoya", "Sowmya",
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Agarwal", "Jain", "Patel", "Shah", "Mehta",
    "Desai", "Joshi", "Kulkarni", "Deshmukh", "Patil", "Pawar", "Jadhav", "Rao",
    "Reddy", "Naidu", "Nair", "Menon", "Pillai", "Iyer", "Subramanian", "Krishnan",
    "Chatterjee", "Banerjee", "Mukherjee", "Sen", "Das", "Bose", "Ghosh", "Roy",
    "Singh", "Kaur", "Gill", "Sandhu", "Dhillon", "Yadav", "Mishra", "Tiwari",
    "Pandey", "Chauhan", "Rathore", "Thakur", "Choudhary", "Khan", "Ansari", "Shaikh",
    "Gogoi", "Baruah", "Mohanty", "Patnaik", "Sahoo", "Rawat", "Bisht", "Pradhan",
]

# Realistic Indian product catalog across all 8 required categories:
# (product_name, min_price_inr, max_price_inr, margin_min, margin_max, export_eligible)
PRODUCTS_BY_CATEGORY: dict[str, list[tuple[str, float, float, float, float, bool]]] = {
    "Electronics": [
        ("boAt Airdopes Wireless Earbuds", 1299, 3499, 0.22, 0.36, True),
        ("Samsung 43-inch 4K Smart TV", 28999, 44999, 0.14, 0.24, False),
        ("Noise ColorFit Smartwatch", 1999, 4999, 0.25, 0.38, True),
        ("Sony Portable Bluetooth Speaker", 3499, 9999, 0.18, 0.30, True),
        ("OnePlus Nord 5G Smartphone", 21999, 34999, 0.12, 0.22, False),
    ],
    "Clothing": [
        ("Fabindia Cotton Kurta Set", 1499, 3499, 0.30, 0.45, True),
        ("Manyavar Silk Festive Sherwani", 7999, 18999, 0.28, 0.42, True),
        ("Biba Embroidered Anarkali Suit", 2499, 6499, 0.30, 0.44, True),
        ("Allen Solly Formal Linen Shirt", 1799, 3299, 0.28, 0.40, True),
        ("Kanjivaram Handloom Silk Saree", 6500, 22000, 0.26, 0.40, True),
    ],
    "Home Appliances": [
        ("Voltas 1.5 Ton Split Inverter AC", 31999, 46999, 0.13, 0.22, False),
        ("Prestige Induction Cooktop", 2299, 4499, 0.20, 0.32, True),
        ("LG Front Load Washing Machine", 27999, 41999, 0.14, 0.23, False),
        ("Philips Air Fryer Digital", 6999, 12999, 0.18, 0.30, True),
        ("Havells Ceiling Fan BLDC", 3199, 5499, 0.20, 0.30, True),
    ],
    "Furniture": [
        ("Sheesham Wood 4-Seater Dining Set", 18999, 34999, 0.22, 0.35, True),
        ("Ergonomic Mesh Office Chair", 5999, 13999, 0.24, 0.36, True),
        ("Solid Teak Coffee Table", 7499, 16999, 0.25, 0.38, True),
        ("Engineered Wood Study Desk", 4499, 9999, 0.22, 0.34, False),
        ("Upholstered Queen Bed Frame", 19999, 36999, 0.20, 0.32, False),
    ],
    "Grocery": [
        ("Daawat Rozana Basmati Rice 5kg", 449, 799, 0.15, 0.26, True),
        ("Organic India Darjeeling Green Tea Pack", 399, 999, 0.26, 0.40, True),
        ("Tata Sampann Premium Spice Hamper", 649, 1499, 0.22, 0.35, True),
        ("Pure Gir Cow Bilona Ghee 1L", 1199, 2199, 0.20, 0.32, True),
        ("Kashmiri Saffron & Dry Fruit Gift Box", 1499, 3999, 0.24, 0.38, True),
    ],
    "Beauty and Personal Care": [
        ("Forest Essentials Ayurvedic Facial Serum", 1699, 3499, 0.32, 0.48, True),
        ("Mamaearth Vitamin C Skincare Combo", 699, 1499, 0.28, 0.42, True),
        ("Kama Ayurveda Kumkumadi Oil", 2199, 4299, 0.34, 0.48, True),
        ("Minimalist Niacinamide & Sunscreen Kit", 799, 1599, 0.26, 0.38, False),
        ("Biotique Herbal Hair Care Regimen", 549, 1299, 0.28, 0.40, True),
    ],
    "Sports and Fitness": [
        ("SG Kashmir Willow Cricket Bat", 2499, 6999, 0.24, 0.36, True),
        ("Yonex Graphite Badminton Racket", 1999, 5499, 0.22, 0.34, True),
        ("Boldfit Cork Eco Yoga Mat 6mm", 1199, 2699, 0.28, 0.42, True),
        ("Adjustable Cast Iron Dumbbell Set 20kg", 2999, 6499, 0.20, 0.32, False),
        ("Nivia Storm Football & Pump Kit", 899, 1999, 0.24, 0.36, True),
    ],
    "Accessories": [
        ("Wildcraft 45L Travel Backpack", 1899, 4299, 0.28, 0.40, True),
        ("Jaipur Handcrafted Leather Laptop Bag", 2999, 6999, 0.30, 0.44, True),
        ("Titan Analog Chronograph Watch", 3999, 11999, 0.24, 0.38, True),
        ("American Tourister Cabin Trolley", 4499, 9999, 0.22, 0.35, False),
        ("Anker 65W GaN Fast Charger", 1999, 3999, 0.24, 0.36, True),
    ],
}


def quantize_inr(amount: float) -> Decimal:
    return Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def build_customers(rng: random.Random) -> list[dict[str, object]]:
    """Generate exactly 20 unique customers for each of the 36 Indian states & UTs (720 total)."""
    customers: list[dict[str, object]] = []
    cid = 1
    for state in sorted(STATE_TO_REGION.keys()):
        region = STATE_TO_REGION[state]
        used_names_in_state: set[str] = set()
        for _ in range(20):
            while True:
                name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
                if name not in used_names_in_state:
                    used_names_in_state.add(name)
                    break
            customers.append({
                "customer_id": cid,
                "customer_name": name,
                "state": state,
                "region": region,
            })
            cid += 1
    return customers


def generate_transactions(
    rng: random.Random,
    customers: list[dict[str, object]],
    total_transactions: int = 1800,
) -> list[dict[str, object]]:
    """Generate realistic transactions ensuring every one of the 720 customers participates."""
    # Flatten product catalog
    catalog: list[tuple[str, str, float, float, float, float, bool]] = []
    for category, items in PRODUCTS_BY_CATEGORY.items():
        for prod_name, pmin, pmax, mmin, mmax, exp_ok in items:
            catalog.append((category, prod_name, pmin, pmax, mmin, mmax, exp_ok))

    # Guarantee at least 1 purchase for all 720 customers, then distribute remaining 1,080 purchases
    tx_customer_pool: list[dict[str, object]] = list(customers)
    extra_needed = total_transactions - len(customers)
    tx_customer_pool.extend(rng.choices(customers, k=extra_needed))
    rng.shuffle(tx_customer_pool)

    start_date = date(2023, 1, 1)
    end_date = date(2026, 12, 8)
    total_days = (end_date - start_date).days

    # Bias dates slightly toward festive months (Oct-Nov) and recent growth years (2024-2026)
    records: list[dict[str, object]] = []
    for tid, cust in enumerate(tx_customer_pool, start=1):
        # Pick year with realistic growth trend across 2023..2026
        yr_choice = rng.choices([2023, 2024, 2025, 2026], weights=[0.16, 0.23, 0.29, 0.32])[0]
        yr_start = date(yr_choice, 1, 1)
        yr_end = date(yr_choice, 12, 8) if yr_choice == 2026 else date(yr_choice, 12, 31)
        d = yr_start + timedelta(days=rng.randint(0, (yr_end - yr_start).days))
        # Clamp strictly within [start_date, end_date]
        if d < start_date:
            d = start_date + timedelta(days=rng.randint(0, total_days))

        year = d.year
        quarter = f"Q{((d.month - 1) // 3) + 1}"
        month = d.strftime("%B")

        _, prod_name, pmin, pmax, mmin, mmax, exp_ok = rng.choice(catalog)
        qty = rng.choices([1, 2, 3, 4], weights=[0.58, 0.25, 0.11, 0.06])[0]

        # Domestic (~82%) vs Export (~18% when product is export-eligible)
        is_export = exp_ok and (rng.random() < 0.22)
        type_of_sale = "Export" if is_export else "Domestic"

        # Export orders tend to have slightly higher bulk quantity and INR-equivalent realization
        if is_export:
            qty = rng.choices([2, 3, 5, 8], weights=[0.35, 0.30, 0.25, 0.10])[0]

        unit_price = rng.uniform(pmin, pmax)
        gross_rev = unit_price * qty

        # Business-justified loss scenario (~4.5% of orders): deep clearance discount or export freight surge
        if rng.random() < 0.045:
            # Loss between -3% and -14% of revenue
            loss_factor = rng.uniform(1.03, 1.14)
            cost_val = gross_rev * loss_factor
        else:
            margin = rng.uniform(mmin, mmax)
            cost_val = gross_rev * (1.0 - margin)

        revenue_dec = quantize_inr(gross_rev)
        cost_dec = quantize_inr(cost_val)
        profit_dec = revenue_dec - cost_dec

        records.append({
            "transaction_id": tid,
            "customer_id": cust["customer_id"],
            "customer_name": cust["customer_name"],
            "state": cust["state"],
            "region": cust["region"],
            "date": d.isoformat(),
            "product": prod_name,
            "revenue": f"{revenue_dec:.2f}",
            "cost": f"{cost_dec:.2f}",
            "profit": f"{profit_dec:.2f}",
            "year": year,
            "quarter": quarter,
            "month": month,
            "type_of_sale": type_of_sale,
        })

    return records


def main() -> None:
    rng = random.Random(SEED)
    customers = build_customers(rng)
    records = generate_transactions(rng, customers, total_transactions=1800)

    fieldnames = [
        "transaction_id",
        "customer_id",
        "customer_name",
        "state",
        "region",
        "date",
        "product",
        "revenue",
        "cost",
        "profit",
        "year",
        "quarter",
        "month",
        "type_of_sale",
    ]
    RAW_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with RAW_OUTPUT.open(mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(
        f"Generated {RAW_OUTPUT.relative_to(BASE_DIR)} -> "
        f"{len(records):,} transactions, {len(customers)} unique customers "
        f"({os.path.getsize(RAW_OUTPUT) / 1024:,.1f} KB)"
    )


if __name__ == "__main__":
    main()
