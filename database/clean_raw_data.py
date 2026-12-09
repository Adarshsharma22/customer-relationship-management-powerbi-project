"""
Clean raw Indian CRM CSV datasets from data/raw/ and write cleaned CSVs to data/cleaned/.

Never modifies files in data/raw/.
Maintains strict referential integrity by remapping merged duplicate customer IDs
across orders and customer_interactions.
"""

from __future__ import annotations

import csv
import os
import re
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "cleaned"

CANONICAL_STATES: dict[str, str] = {
    "andhra pradesh": "Andhra Pradesh",
    "arunachal pradesh": "Arunachal Pradesh",
    "assam": "Assam",
    "bihar": "Bihar",
    "chhattisgarh": "Chhattisgarh",
    "goa": "Goa",
    "gujarat": "Gujarat",
    "haryana": "Haryana",
    "himachal pradesh": "Himachal Pradesh",
    "jharkhand": "Jharkhand",
    "karnataka": "Karnataka",
    "kerala": "Kerala",
    "madhya pradesh": "Madhya Pradesh",
    "maharashtra": "Maharashtra",
    "manipur": "Manipur",
    "meghalaya": "Meghalaya",
    "mizoram": "Mizoram",
    "nagaland": "Nagaland",
    "odisha": "Odisha",
    "punjab": "Punjab",
    "rajasthan": "Rajasthan",
    "sikkim": "Sikkim",
    "tamil nadu": "Tamil Nadu",
    "telangana": "Telangana",
    "tripura": "Tripura",
    "uttar pradesh": "Uttar Pradesh",
    "uttarakhand": "Uttarakhand",
    "west bengal": "West Bengal",
    "andaman and nicobar islands": "Andaman and Nicobar Islands",
    "chandigarh": "Chandigarh",
    "dadra and nagar haveli and daman and diu": "Dadra and Nagar Haveli and Daman and Diu",
    "delhi": "Delhi",
    "jammu and kashmir": "Jammu and Kashmir",
    "ladakh": "Ladakh",
    "lakshadweep": "Lakshadweep",
    "puducherry": "Puducherry",
}

STATE_DEFAULT_CITY_PIN: dict[str, tuple[str, str]] = {
    "Andhra Pradesh": ("Visakhapatnam", "530001"),
    "Arunachal Pradesh": ("Itanagar", "791111"),
    "Assam": ("Guwahati", "781001"),
    "Bihar": ("Patna", "800001"),
    "Chhattisgarh": ("Raipur", "492001"),
    "Goa": ("Panaji", "403001"),
    "Gujarat": ("Ahmedabad", "380001"),
    "Haryana": ("Gurugram", "122001"),
    "Himachal Pradesh": ("Shimla", "171001"),
    "Jharkhand": ("Ranchi", "834001"),
    "Karnataka": ("Bengaluru", "560001"),
    "Kerala": ("Kochi", "682001"),
    "Madhya Pradesh": ("Indore", "452001"),
    "Maharashtra": ("Mumbai", "400001"),
    "Manipur": ("Imphal", "795001"),
    "Meghalaya": ("Shillong", "793001"),
    "Mizoram": ("Aizawl", "796001"),
    "Nagaland": ("Kohima", "797001"),
    "Odisha": ("Bhubaneswar", "751001"),
    "Punjab": ("Ludhiana", "141001"),
    "Rajasthan": ("Jaipur", "302001"),
    "Sikkim": ("Gangtok", "737101"),
    "Tamil Nadu": ("Chennai", "600001"),
    "Telangana": ("Hyderabad", "500001"),
    "Tripura": ("Agartala", "799001"),
    "Uttar Pradesh": ("Lucknow", "226001"),
    "Uttarakhand": ("Dehradun", "248001"),
    "West Bengal": ("Kolkata", "700001"),
    "Andaman and Nicobar Islands": ("Port Blair", "744101"),
    "Chandigarh": ("Chandigarh", "160001"),
    "Dadra and Nagar Haveli and Daman and Diu": ("Silvassa", "396230"),
    "Delhi": ("New Delhi", "110001"),
    "Jammu and Kashmir": ("Jammu", "180001"),
    "Ladakh": ("Leh", "194101"),
    "Lakshadweep": ("Kavaratti", "682555"),
    "Puducherry": ("Puducherry", "605001"),
}

CANONICAL_CITIES: dict[str, str] = {
    "vasco da gama": "Vasco da Gama",
    "mani majra": "Mani Majra",
    "port blair": "Port Blair",
    "car nicobar": "Car Nicobar",
    "new delhi": "New Delhi",
}

CANONICAL_GENDERS = {
    "male": "Male",
    "female": "Female",
    "non-binary": "Non-Binary",
    "prefer not to say": "Prefer Not to Say",
}

CANONICAL_SEGMENTS = {
    "new": "New",
    "regular": "Regular",
    "premium": "Premium",
    "vip": "VIP",
    "at-risk": "At-Risk",
}

CANONICAL_CATEGORIES = {
    "electronics": "Electronics",
    "smartphones & accessories": "Smartphones & Accessories",
    "fashion & ethnic wear": "Fashion & Ethnic Wear",
    "home & kitchen": "Home & Kitchen",
    "groceries & staples": "Groceries & Staples",
    "beauty & personal care": "Beauty & Personal Care",
    "books & stationery": "Books & Stationery",
    "sports & fitness": "Sports & Fitness",
    "home appliances": "Home Appliances",
    "footwear & bags": "Footwear & Bags",
}

CANONICAL_ORDER_STATUSES = {
    "completed": "Completed",
    "shipped": "Shipped",
    "processing": "Processing",
    "pending": "Pending",
    "cancelled": "Cancelled",
    "returned": "Returned",
}

CANONICAL_PAYMENT_METHODS = {
    "upi": "UPI",
    "credit card": "Credit Card",
    "debit card": "Debit Card",
    "net banking": "Net Banking",
    "cash on delivery": "Cash on Delivery",
    "wallet": "Wallet",
}

CANONICAL_PAYMENT_STATUSES = {
    "success": "Success",
    "pending": "Pending",
    "failed": "Failed",
    "refunded": "Refunded",
}

CANONICAL_INTERACTION_TYPES = {
    "support ticket": "Support Ticket",
    "product inquiry": "Product Inquiry",
    "complaint": "Complaint",
    "feedback": "Feedback",
    "return request": "Return Request",
    "order follow-up": "Order Follow-up",
    "loyalty inquiry": "Loyalty Inquiry",
}

CANONICAL_CHANNELS = {
    "phone": "Phone",
    "email": "Email",
    "whatsapp": "WhatsApp",
    "live chat": "Live Chat",
    "in-app support": "In-App Support",
    "social media": "Social Media",
}

EMAIL_RE = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$")
PHONE_RE = re.compile(r"^\+91[6-9][0-9]{9}$")
PIN_RE = re.compile(r"^[1-9][0-9]{5}$")


def norm_space(value: str) -> str:
    """Collapse consecutive whitespace and strip ends."""
    return re.sub(r"\s+", " ", (value or "")).strip()


def clean_date(value: str) -> str:
    """Parse and standardise date string to ISO YYYY-MM-DD."""
    s = norm_space(value)
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    return s


def clean_email(raw: str) -> tuple[str, str]:
    """Return (cleaned_email_or_empty, status_flag: valid|repaired|unrepairable|missing)."""
    s = norm_space(raw).lower()
    if not s:
        return "", "missing"
    if EMAIL_RE.match(s):
        return s, "valid"

    # Attempt deterministic repairs (internal spaces, double dots, double @)
    repaired = re.sub(r"\s+", "", s)
    repaired = repaired.replace("@@", "@")
    if "@" in repaired:
        local, domain = repaired.split("@", 1)
        local = re.sub(r"\.{2,}", ".", local).strip(".")
        repaired = f"{local}@{domain}"

    if EMAIL_RE.match(repaired):
        return repaired, "repaired"
    return "", "unrepairable"


def clean_phone(raw: str) -> tuple[str, str]:
    """Return (cleaned_phone_or_empty, status_flag: valid|repaired|unrepairable|missing)."""
    s = norm_space(raw)
    if not s:
        return "", "missing"
    if PHONE_RE.match(s):
        return s, "valid"

    compact = re.sub(r"[\s\-()]+", "", s)
    if re.match(r"^[6-9][0-9]{9}$", compact):
        return f"+91{compact}", "repaired"
    if re.match(r"^0[6-9][0-9]{9}$", compact):
        return f"+91{compact[1:]}", "repaired"
    if PHONE_RE.match(compact):
        return compact, "repaired"
    return "", "unrepairable"


def clean_city(raw: str, canonical_state: str) -> tuple[str, bool]:
    """Standardise city name or impute from state if missing."""
    s = norm_space(raw)
    if not s:
        return STATE_DEFAULT_CITY_PIN[canonical_state][0], True
    lower = s.lower()
    return CANONICAL_CITIES.get(lower, s.title()), False


def read_csv(filename: str) -> list[dict[str, str]]:
    with open(RAW_DIR / filename, mode="r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(filename: str, fieldnames: list[str], rows: list[dict[str, object]]) -> Path:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    path = CLEAN_DIR / filename
    with open(path, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path


def clean_customers(raw_rows: list[dict[str, str]]) -> tuple[list[dict[str, object]], dict[int, int], dict[str, int]]:
    stats: dict[str, int] = {
        "raw_rows": len(raw_rows),
        "exact_id_dups_removed": 0,
        "profile_dups_merged": 0,
        "emails_repaired": 0,
        "emails_nullified": 0,
        "phones_repaired": 0,
        "phones_nullified": 0,
        "cities_imputed": 0,
        "pincodes_imputed": 0,
        "genders_imputed": 0,
        "ages_nullified": 0,
    }

    normalized: list[dict[str, object]] = []
    for r in raw_rows:
        cid = int(norm_space(r["customer_id"]))
        first_name = norm_space(r["first_name"]).title()
        last_name = norm_space(r["last_name"]).title()

        g_raw = norm_space(r["gender"]).lower()
        gender = CANONICAL_GENDERS.get(g_raw, "")
        if not gender:
            gender = "Prefer Not to Say"
            stats["genders_imputed"] += 1

        age_raw = norm_space(r["age"])
        age: str = ""
        if age_raw.isdigit() and 18 <= int(age_raw) <= 100:
            age = str(int(age_raw))
        else:
            stats["ages_nullified"] += 1

        email, e_status = clean_email(r["email"])
        if e_status == "repaired":
            stats["emails_repaired"] += 1
        elif e_status in ("missing", "unrepairable"):
            stats["emails_nullified"] += 1

        phone, p_status = clean_phone(r["phone"])
        if p_status == "repaired":
            stats["phones_repaired"] += 1
        elif p_status in ("missing", "unrepairable"):
            stats["phones_nullified"] += 1

        state_key = norm_space(r["state"]).lower()
        state = CANONICAL_STATES[state_key]

        city, city_imputed = clean_city(r["city"], state)
        if city_imputed:
            stats["cities_imputed"] += 1

        pin = norm_space(r["pincode"])
        if not PIN_RE.match(pin):
            pin = STATE_DEFAULT_CITY_PIN[state][1]
            stats["pincodes_imputed"] += 1

        reg_date = clean_date(r["registration_date"])
        seg = CANONICAL_SEGMENTS.get(norm_space(r["customer_segment"]).lower(), "Regular")

        normalized.append({
            "customer_id": cid,
            "first_name": first_name,
            "last_name": last_name,
            "gender": gender,
            "age": age,
            "email": email,
            "phone": phone,
            "state": state,
            "city": city,
            "pincode": pin,
            "registration_date": reg_date,
            "customer_segment": seg,
        })

    # Pass 1: Deduplicate identical customer_id (keep highest completeness score)
    by_id: dict[int, dict[str, object]] = {}
    for row in normalized:
        cid = int(row["customer_id"])
        score = sum(1 for k in ("email", "phone", "age") if row[k])
        if cid not in by_id:
            by_id[cid] = row
        else:
            stats["exact_id_dups_removed"] += 1
            prev_score = sum(1 for k in ("email", "phone", "age") if by_id[cid][k])
            if score > prev_score:
                by_id[cid] = row

    # Pass 2: Merge duplicate customer profiles (matching email, phone, or identity signature)
    email_owner: dict[str, int] = {}
    phone_owner: dict[str, int] = {}
    sig_owner: dict[tuple[str, str, str, str], int] = {}
    id_remap: dict[int, int] = {}
    canonical_rows: dict[int, dict[str, object]] = {}

    for cid in sorted(by_id.keys()):
        row = by_id[cid]
        email = str(row["email"])
        phone = str(row["phone"])
        sig = (
            str(row["first_name"]).lower(),
            str(row["last_name"]).lower(),
            str(row["state"]).lower(),
            str(row["registration_date"]),
        )

        target_id: int | None = None
        if email and email in email_owner:
            target_id = email_owner[email]
        elif phone and phone in phone_owner:
            target_id = phone_owner[phone]
        elif sig in sig_owner:
            # Verify not just coincidental name+state+date: require at least one contact match or missing contact
            cand = canonical_rows[sig_owner[sig]]
            if (not email or not cand["email"] or email == cand["email"]) and (
                not phone or not cand["phone"] or phone == cand["phone"]
            ):
                target_id = sig_owner[sig]

        if target_id is not None and target_id != cid:
            id_remap[cid] = target_id
            stats["profile_dups_merged"] += 1
            # Survivorship: enrich canonical row if it was missing email/phone/age
            target = canonical_rows[target_id]
            if not target["email"] and email and email not in email_owner:
                target["email"] = email
                email_owner[email] = target_id
            if not target["phone"] and phone and phone not in phone_owner:
                target["phone"] = phone
                phone_owner[phone] = target_id
            if not target["age"] and row["age"]:
                target["age"] = row["age"]
        else:
            canonical_rows[cid] = row
            id_remap[cid] = cid
            if email:
                email_owner[email] = cid
            if phone:
                phone_owner[phone] = cid
            sig_owner.setdefault(sig, cid)

    cleaned = [canonical_rows[cid] for cid in sorted(canonical_rows.keys())]
    stats["cleaned_rows"] = len(cleaned)
    return cleaned, id_remap, stats


def clean_products(raw_rows: list[dict[str, str]]) -> tuple[list[dict[str, object]], set[int], dict[str, int]]:
    seen_ids: set[int] = set()
    cleaned: list[dict[str, object]] = []
    invalid_price = 0
    dup_ids = 0

    for r in raw_rows:
        pid = int(norm_space(r["product_id"]))
        if pid in seen_ids:
            dup_ids += 1
            continue
        price = float(norm_space(r["price"]))
        if price <= 0:
            invalid_price += 1
            continue
        seen_ids.add(pid)
        cleaned.append({
            "product_id": pid,
            "product_name": norm_space(r["product_name"]),
            "category": CANONICAL_CATEGORIES.get(norm_space(r["category"]).lower(), norm_space(r["category"]).title()),
            "price": f"{price:.2f}",
        })

    return cleaned, seen_ids, {
        "raw_rows": len(raw_rows),
        "cleaned_rows": len(cleaned),
        "dup_ids_removed": dup_ids,
        "invalid_price_removed": invalid_price,
    }


def clean_orders_items_payments(
    raw_orders: list[dict[str, str]],
    raw_items: list[dict[str, str]],
    raw_payments: list[dict[str, str]],
    id_remap: dict[int, int],
    valid_customer_ids: set[int],
    valid_product_ids: set[int],
) -> tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, object]], dict[str, int]]:
    stats: dict[str, int] = {
        "orders_raw": len(raw_orders),
        "orders_remapped_customer": 0,
        "orders_payment_backfilled": 0,
        "orders_orphans_removed": 0,
        "items_raw": len(raw_items),
        "items_invalid_removed": 0,
        "payments_raw": len(raw_payments),
        "payments_dup_removed": 0,
        "payments_orphans_removed": 0,
    }

    # Lookup payment_method by order_id from payments_raw for backfilling missing order payment methods
    payment_method_by_order: dict[int, str] = {}
    for p in raw_payments:
        oid = int(norm_space(p["order_id"]))
        pm = CANONICAL_PAYMENT_METHODS.get(norm_space(p["payment_method"]).lower(), "")
        if pm and oid not in payment_method_by_order:
            payment_method_by_order[oid] = pm

    # Clean orders
    orders_by_id: dict[int, dict[str, object]] = {}
    for o in raw_orders:
        oid = int(norm_space(o["order_id"]))
        if oid in orders_by_id:
            continue
        raw_cid = int(norm_space(o["customer_id"]))
        cid = id_remap.get(raw_cid, raw_cid)
        if cid != raw_cid:
            stats["orders_remapped_customer"] += 1
        if cid not in valid_customer_ids:
            stats["orders_orphans_removed"] += 1
            continue

        pm = CANONICAL_PAYMENT_METHODS.get(norm_space(o["payment_method"]).lower(), "")
        if not pm:
            pm = payment_method_by_order.get(oid, "UPI")
            stats["orders_payment_backfilled"] += 1

        total_amount = float(norm_space(o["total_amount"]))
        if total_amount < 0:
            continue

        orders_by_id[oid] = {
            "order_id": oid,
            "customer_id": cid,
            "order_date": clean_date(o["order_date"]),
            "order_status": CANONICAL_ORDER_STATUSES.get(norm_space(o["order_status"]).lower(), "Processing"),
            "payment_method": pm,
            "total_amount": f"{total_amount:.2f}",
        }

    valid_order_ids = set(orders_by_id.keys())

    # Clean order items & recalculate order total if any discrepancy exists
    items_cleaned: list[dict[str, object]] = []
    seen_item_ids: set[int] = set()
    order_sums: dict[int, float] = {oid: 0.0 for oid in valid_order_ids}

    for it in raw_items:
        iid = int(norm_space(it["order_item_id"]))
        oid = int(norm_space(it["order_id"]))
        pid = int(norm_space(it["product_id"]))
        qty = int(norm_space(it["quantity"]))
        unit_price = float(norm_space(it["unit_price"]))

        if iid in seen_item_ids or oid not in valid_order_ids or pid not in valid_product_ids or qty <= 0 or unit_price <= 0:
            stats["items_invalid_removed"] += 1
            continue
        seen_item_ids.add(iid)
        order_sums[oid] += qty * unit_price
        items_cleaned.append({
            "order_item_id": iid,
            "order_id": oid,
            "product_id": pid,
            "quantity": qty,
            "unit_price": f"{unit_price:.2f}",
        })

    total_reconciled = 0
    for oid, o_row in orders_by_id.items():
        computed = round(order_sums[oid], 2)
        if abs(float(str(o_row["total_amount"])) - computed) > 0.01:
            o_row["total_amount"] = f"{computed:.2f}"
            total_reconciled += 1
    stats["orders_total_reconciled"] = total_reconciled

    # Clean payments
    payments_cleaned: list[dict[str, object]] = []
    seen_pay_ids: set[int] = set()
    seen_tx_sigs: set[tuple[int, str, str, str, str]] = set()

    for p in raw_payments:
        pay_id = int(norm_space(p["payment_id"]))
        oid = int(norm_space(p["order_id"]))
        if oid not in valid_order_ids:
            stats["payments_orphans_removed"] += 1
            continue
        amount = float(norm_space(p["amount"]))
        if amount < 0:
            continue

        p_date = clean_date(p["payment_date"])
        p_method = CANONICAL_PAYMENT_METHODS.get(norm_space(p["payment_method"]).lower(), "UPI")
        p_status = CANONICAL_PAYMENT_STATUSES.get(norm_space(p["payment_status"]).lower(), "Pending")
        tx_sig = (oid, p_date, p_method, p_status, f"{amount:.2f}")

        if pay_id in seen_pay_ids or tx_sig in seen_tx_sigs:
            stats["payments_dup_removed"] += 1
            continue

        seen_pay_ids.add(pay_id)
        seen_tx_sigs.add(tx_sig)
        payments_cleaned.append({
            "payment_id": pay_id,
            "order_id": oid,
            "payment_date": p_date,
            "payment_method": p_method,
            "payment_status": p_status,
            "amount": f"{amount:.2f}",
        })

    orders_cleaned = [orders_by_id[oid] for oid in sorted(orders_by_id.keys())]
    stats["orders_cleaned"] = len(orders_cleaned)
    stats["items_cleaned"] = len(items_cleaned)
    stats["payments_cleaned"] = len(payments_cleaned)
    return orders_cleaned, items_cleaned, payments_cleaned, stats


def clean_interactions(
    raw_rows: list[dict[str, str]],
    id_remap: dict[int, int],
    valid_customer_ids: set[int],
) -> tuple[list[dict[str, object]], dict[str, int]]:
    stats: dict[str, int] = {
        "raw_rows": len(raw_rows),
        "remapped_customer": 0,
        "remarks_filled": 0,
        "orphans_removed": 0,
    }
    cleaned: list[dict[str, object]] = []
    seen_ids: set[int] = set()

    for r in raw_rows:
        iid = int(norm_space(r["interaction_id"]))
        if iid in seen_ids:
            continue
        raw_cid = int(norm_space(r["customer_id"]))
        cid = id_remap.get(raw_cid, raw_cid)
        if cid != raw_cid:
            stats["remapped_customer"] += 1
        if cid not in valid_customer_ids:
            stats["orphans_removed"] += 1
            continue

        remarks = norm_space(r["remarks"])
        if not remarks:
            remarks = "No remarks recorded"
            stats["remarks_filled"] += 1

        seen_ids.add(iid)
        cleaned.append({
            "interaction_id": iid,
            "customer_id": cid,
            "interaction_date": clean_date(r["interaction_date"]),
            "interaction_type": CANONICAL_INTERACTION_TYPES.get(
                norm_space(r["interaction_type"]).lower(), "Support Ticket"
            ),
            "interaction_channel": CANONICAL_CHANNELS.get(
                norm_space(r["interaction_channel"]).lower(), "Email"
            ),
            "remarks": remarks,
        })

    stats["cleaned_rows"] = len(cleaned)
    return cleaned, stats


def main() -> None:
    raw_customers = read_csv("customers_raw.csv")
    raw_products = read_csv("products_raw.csv")
    raw_orders = read_csv("orders_raw.csv")
    raw_items = read_csv("order_items_raw.csv")
    raw_payments = read_csv("payments_raw.csv")
    raw_interactions = read_csv("customer_interactions_raw.csv")

    customers_cleaned, id_remap, cust_stats = clean_customers(raw_customers)
    valid_cids = {int(c["customer_id"]) for c in customers_cleaned}

    products_cleaned, valid_pids, prod_stats = clean_products(raw_products)

    orders_cleaned, items_cleaned, payments_cleaned, tx_stats = clean_orders_items_payments(
        raw_orders, raw_items, raw_payments, id_remap, valid_cids, valid_pids
    )

    interactions_cleaned, int_stats = clean_interactions(raw_interactions, id_remap, valid_cids)

    outputs = [
        ("customers_cleaned.csv", [
            "customer_id", "first_name", "last_name", "gender", "age",
            "email", "phone", "state", "city", "pincode",
            "registration_date", "customer_segment",
        ], customers_cleaned),
        ("products_cleaned.csv", [
            "product_id", "product_name", "category", "price",
        ], products_cleaned),
        ("orders_cleaned.csv", [
            "order_id", "customer_id", "order_date", "order_status",
            "payment_method", "total_amount",
        ], orders_cleaned),
        ("order_items_cleaned.csv", [
            "order_item_id", "order_id", "product_id", "quantity", "unit_price",
        ], items_cleaned),
        ("payments_cleaned.csv", [
            "payment_id", "order_id", "payment_date", "payment_method",
            "payment_status", "amount",
        ], payments_cleaned),
        ("customer_interactions_cleaned.csv", [
            "interaction_id", "customer_id", "interaction_date",
            "interaction_type", "interaction_channel", "remarks",
        ], interactions_cleaned),
    ]

    for fname, cols, data in outputs:
        path = write_csv(fname, cols, data)
        print(f"Cleaned {path.name:<36} -> {len(data):>6,} rows ({os.path.getsize(path) / 1024:,.1f} KB)")

    print("\n--- Cleaning Summary ---")
    print("Customers:", cust_stats)
    print("Products:", prod_stats)
    print("Orders/Items/Payments:", tx_stats)
    print("Interactions:", int_stats)


if __name__ == "__main__":
    main()
