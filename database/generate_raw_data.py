"""
Generate synthetic Indian CRM raw datasets with realistic data quality issues.

Outputs CSV files to data/raw/:
  - customers_raw.csv             (5,250 rows across all 28 States & 8 UTs)
  - products_raw.csv              (1,050 products in INR)
  - orders_raw.csv                (10,500 orders)
  - order_items_raw.csv           (~21,000+ line items)
  - payments_raw.csv              (~10,850 payment records)
  - customer_interactions_raw.csv (5,500 customer interactions)

All records are 100% fictional and deterministically generated (seed=42).
"""

from __future__ import annotations

import csv
import os
import random
from datetime import date, timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

SEED = int(os.getenv("CRM_RANDOM_SEED", "42"))
RAW_DATA_DIR = BASE_DIR / "data" / "raw"

# All 28 Indian States and 8 Union Territories with realistic cities and base PIN codes
INDIA_LOCATIONS: dict[str, list[tuple[str, int]]] = {
    # 28 States
    "Andhra Pradesh": [("Visakhapatnam", 530001), ("Vijayawada", 520001), ("Guntur", 522001), ("Tirupati", 517501)],
    "Arunachal Pradesh": [("Itanagar", 791111), ("Naharlagun", 791110), ("Tawang", 790104), ("Pasighat", 791102)],
    "Assam": [("Guwahati", 781001), ("Silchar", 788001), ("Dibrugarh", 786001), ("Jorhat", 785001)],
    "Bihar": [("Patna", 800001), ("Gaya", 823001), ("Bhagalpur", 812001), ("Muzaffarpur", 842001)],
    "Chhattisgarh": [("Raipur", 492001), ("Bhilai", 490001), ("Bilaspur", 495001), ("Korba", 495677)],
    "Goa": [("Panaji", 403001), ("Margao", 403601), ("Vasco da Gama", 403802), ("Mapusa", 403507)],
    "Gujarat": [("Ahmedabad", 380001), ("Surat", 395001), ("Vadodara", 390001), ("Rajkot", 360001), ("Gandhinagar", 382010)],
    "Haryana": [("Gurugram", 122001), ("Faridabad", 121001), ("Panipat", 132103), ("Ambala", 134003)],
    "Himachal Pradesh": [("Shimla", 171001), ("Dharamshala", 176215), ("Mandi", 175001), ("Solan", 173212)],
    "Jharkhand": [("Ranchi", 834001), ("Jamshedpur", 831001), ("Dhanbad", 826001), ("Bokaro", 827001)],
    "Karnataka": [("Bengaluru", 560001), ("Mysuru", 570001), ("Mangaluru", 575001), ("Hubballi", 580020)],
    "Kerala": [("Kochi", 682001), ("Thiruvananthapuram", 695001), ("Kozhikode", 673001), ("Thrissur", 680001)],
    "Madhya Pradesh": [("Indore", 452001), ("Bhopal", 462001), ("Jabalpur", 482001), ("Gwalior", 474001)],
    "Maharashtra": [("Mumbai", 400001), ("Pune", 411001), ("Nagpur", 440001), ("Nashik", 422001), ("Thane", 400601)],
    "Manipur": [("Imphal", 795001), ("Thoubal", 795138), ("Churachandpur", 795128)],
    "Meghalaya": [("Shillong", 793001), ("Tura", 794001), ("Jowai", 793150)],
    "Mizoram": [("Aizawl", 796001), ("Lunglei", 796701), ("Champhai", 796321)],
    "Nagaland": [("Kohima", 797001), ("Dimapur", 797112), ("Mokokchung", 798601)],
    "Odisha": [("Bhubaneswar", 751001), ("Cuttack", 753001), ("Rourkela", 769001), ("Puri", 752001)],
    "Punjab": [("Ludhiana", 141001), ("Amritsar", 143001), ("Jalandhar", 144001), ("Patiala", 147001)],
    "Rajasthan": [("Jaipur", 302001), ("Jodhpur", 342001), ("Udaipur", 313001), ("Kota", 324001)],
    "Sikkim": [("Gangtok", 737101), ("Namchi", 737126), ("Gyalshing", 737111)],
    "Tamil Nadu": [("Chennai", 600001), ("Coimbatore", 641001), ("Madurai", 625001), ("Tiruchirappalli", 620001)],
    "Telangana": [("Hyderabad", 500001), ("Warangal", 506002), ("Nizamabad", 503001), ("Karimnagar", 505001)],
    "Tripura": [("Agartala", 799001), ("Udaipur", 799120), ("Dharmanagar", 799250)],
    "Uttar Pradesh": [("Lucknow", 226001), ("Noida", 201301), ("Kanpur", 208001), ("Varanasi", 221001), ("Agra", 282001)],
    "Uttarakhand": [("Dehradun", 248001), ("Haridwar", 249401), ("Haldwani", 263139), ("Rishikesh", 249201)],
    "West Bengal": [("Kolkata", 700001), ("Howrah", 711101), ("Siliguri", 734001), ("Durgapur", 713201)],
    # 8 Union Territories
    "Andaman and Nicobar Islands": [("Port Blair", 744101), ("Diglipur", 744202), ("Car Nicobar", 744301)],
    "Chandigarh": [("Chandigarh", 160001), ("Mani Majra", 160101)],
    "Dadra and Nagar Haveli and Daman and Diu": [("Silvassa", 396230), ("Daman", 396210), ("Diu", 362520)],
    "Delhi": [("New Delhi", 110001), ("Dwarka", 110075), ("Rohini", 110085), ("Saket", 110017)],
    "Jammu and Kashmir": [("Jammu", 180001), ("Srinagar", 190001), ("Anantnag", 192101), ("Udhampur", 182101)],
    "Ladakh": [("Leh", 194101), ("Kargil", 194103), ("Nubra", 194401)],
    "Lakshadweep": [("Kavaratti", 682555), ("Agatti", 682553), ("Minicoy", 682559)],
    "Puducherry": [("Puducherry", 605001), ("Karaikal", 609602), ("Yanam", 533464)],
}

MALE_FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan", "Krishna", "Ishaan",
    "Rohan", "Karthik", "Siddharth", "Rahul", "Vikram", "Nikhil", "Pranav", "Varun", "Kunal", "Harsh",
    "Dev", "Yash", "Manish", "Suresh", "Rajesh", "Ramesh", "Ankit", "Gaurav", "Deepak", "Tarun",
    "Abhishek", "Akash", "Mohit", "Sumit", "Naveen", "Pankaj", "Sanjay", "Ajay", "Vijay", "Ashish",
    "Tushar", "Mayank", "Shubham", "Rishabh", "Arnav", "Kabir", "Dhruv", "Parth", "Darshan", "Tejas",
    "Imran", "Farhan", "Sameer", "Zaid", "Gurpreet", "Harpreet", "Jaspreet", "Manpreet", "Aakash", "Nitin",
]

FEMALE_FIRST_NAMES = [
    "Aadhya", "Ananya", "Diya", "Saanvi", "Pari", "Anika", "Navya", "Myra", "Aarohi", "Ira",
    "Priya", "Neha", "Pooja", "Sneha", "Kavya", "Divya", "Shruti", "Nandini", "Meera", "Riya",
    "Anjali", "Swati", "Rashmi", "Komal", "Preeti", "Sunita", "Anita", "Rekha", "Geeta", "Sita",
    "Lakshmi", "Bhavna", "Tanvi", "Ishita", "Kritika", "Sakshi", "Aditi", "Nisha", "Pallavi", "Radhika",
    "Shreya", "Simran", "Harleen", "Ayesha", "Fatima", "Zoya", "Sana", "Deepika", "Vidya", "Madhuri",
    "Aishwarya", "Keerthi", "Revathi", "Sowmya", "Vaishnavi", "Chaitra", "Mitali", "Payal", "Roshni", "Sonal",
]

NEUTRAL_FIRST_NAMES = [
    "Kiran", "Sagar", "Suman", "Jyoti", "Arya", "Krishna", "Noor", "Sam", "Robin", "Chandra",
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Agarwal", "Jain", "Patel", "Shah", "Mehta", "Desai", "Joshi",
    "Kulkarni", "Deshmukh", "Patil", "Pawar", "Jadhav", "More", "Bhat", "Rao", "Reddy", "Naidu",
    "Nair", "Menon", "Pillai", "Iyer", "Iyengar", "Subramanian", "Krishnan", "Sundaram", "Natarajan", "Murugan",
    "Chatterjee", "Banerjee", "Mukherjee", "Sen", "Das", "Bose", "Ghosh", "Roy", "Sarkar", "Dutta",
    "Singh", "Kaur", "Gill", "Sandhu", "Dhillon", "Sidhu", "Yadav", "Mishra", "Tiwari", "Pandey",
    "Tripathi", "Dubey", "Shukla", "Chauhan", "Rathore", "Rajput", "Solanki", "Parmar", "Thakur", "Choudhary",
    "Khan", "Ansari", "Shaikh", "Siddiqui", "Qureshi", "Pathan", "Malik", "Bhatt", "Negi", "Rawat",
    "Bisht", "Gogoi", "Baruah", "Hazarika", "Dasgupta", "Mohanty", "Patnaik", "Sahoo", "Behera", "Pradhan",
]

EMAIL_DOMAINS = [
    "gmail.com", "yahoo.co.in", "rediffmail.com", "outlook.in", "hotmail.com",
    "yahoo.in", "live.in", "proton.me", "icloud.com", "zohomail.in",
]

CUSTOMER_SEGMENTS = ["New", "Regular", "Premium", "VIP", "At-Risk"]
SEGMENT_WEIGHTS = [0.18, 0.42, 0.22, 0.08, 0.10]

ORDER_STATUSES = ["Completed", "Shipped", "Processing", "Pending", "Cancelled", "Returned"]
ORDER_STATUS_WEIGHTS = [0.58, 0.14, 0.08, 0.06, 0.08, 0.06]

PAYMENT_METHODS = ["UPI", "Credit Card", "Debit Card", "Net Banking", "Cash on Delivery", "Wallet"]
PAYMENT_METHOD_WEIGHTS = [0.42, 0.18, 0.15, 0.09, 0.10, 0.06]

INTERACTION_TYPES = [
    "Support Ticket", "Product Inquiry", "Complaint", "Feedback",
    "Return Request", "Order Follow-up", "Loyalty Inquiry",
]
INTERACTION_CHANNELS = ["Phone", "Email", "WhatsApp", "Live Chat", "In-App Support", "Social Media"]

PRODUCT_CATALOG_TEMPLATES: dict[str, tuple[tuple[float, float], list[str], list[str]]] = {
    "Electronics": (
        (799, 74999),
        ["boAt", "Noise", "Sony", "Samsung", "JBL", "LG", "Mi", "OnePlus", "Portronics", "Zebronics"],
        ["Wireless Earbuds", "Bluetooth Speaker", "Smart LED TV", "Soundbar", "Power Bank", "Smartwatch", "Webcam", "Monitor", "Tablet", "Headphones"],
    ),
    "Smartphones & Accessories": (
        (299, 69999),
        ["Realme", "Redmi", "Samsung", "OnePlus", "Vivo", "Oppo", "iQOO", "Spigen", "Anker", "Belkin"],
        ["5G Smartphone", "Fast Charger 65W", "Tempered Glass", "Silicone Back Cover", "Braided USB-C Cable", "Car Mobile Mount", "MagSafe Power Bank", "Wireless Charging Pad"],
    ),
    "Fashion & Ethnic Wear": (
        (399, 8999),
        ["Fabindia", "Biba", "Manyavar", "W", "Allen Solly", "Peter England", "Raymond", "Aurelia", "Van Heusen", "Max"],
        ["Cotton Kurta", "Silk Saree", "Formal Shirt", "Denim Jeans", "Chino Trousers", "Anarkali Suit", "Nehru Jacket", "Dupatta", "Polo T-Shirt", "Ethnic Sherwani"],
    ),
    "Home & Kitchen": (
        (249, 18999),
        ["Prestige", "Hawkins", "Milton", "Cello", "Pigeon", "Borosil", "Butterfly", "Bajaj", "Philips", "Wonderchef"],
        ["Pressure Cooker", "Mixer Grinder", "Insulated Flask", "Glass Lunch Box", "Non-Stick Tawa", "Induction Cooktop", "Electric Kettle", "Air Fryer", "Dinner Set", "Copper Water Bottle"],
    ),
    "Groceries & Staples": (
        (99, 2499),
        ["Tata", "Aashirvaad", "Fortune", "Daawat", "Amul", "Organic India", "24 Mantra", "Saffola", "MTR", "Haldiram's"],
        ["Basmati Rice 5kg", "Whole Wheat Atta 10kg", "Cold Pressed Mustard Oil", "Pure Cow Ghee 1L", "Assam CTC Tea", "Filter Coffee Powder", "Turmeric Powder", "Toor Dal 2kg", "Almonds 500g", "Masala Combo Pack"],
    ),
    "Beauty & Personal Care": (
        (149, 3499),
        ["Mamaearth", "Minimalist", "Forest Essentials", "Kama Ayurveda", "Biotique", "Plum", "Lakme", "Himalaya", "Nivea", "Dot & Key"],
        ["Vitamin C Serum", "Sunscreen SPF 50", "Herbal Face Wash", "Onion Hair Oil", "Moisturizing Lotion", "Ayurvedic Shampoo", "Kajal Eyeliner", "Lip Balm", "Beard Grooming Kit", "Aloe Vera Gel"],
    ),
    "Books & Stationery": (
        (120, 2999),
        ["Penguin India", "HarperCollins", "Arihant", "Classmate", "Parker", "Camlin", "Rupa", "Jaico", "Scholastic", "Cello"],
        ["Competitive Exam Guide", "Hardcover Fiction Novel", "Business Strategy Book", "Spiral Notebook Pack", "Fountain Pen Set", "Acrylic Paint Kit", "Desk Organizer", "Planner Diary 2026", "Indian History Volume", "Python Data Handbook"],
    ),
    "Sports & Fitness": (
        (299, 24999),
        ["Nivia", "Cosco", "SG", "Yonex", "Decathlon", "Boldfit", "Strauss", "Kore", "Vector X", "DSC"],
        ["Yoga Mat 6mm", "Cricket Bat English Willow", "Badminton Racket", "Adjustable Dumbbell Set", "Football Size 5", "Skipping Rope", "Resistance Bands", "Gym Duffel Bag", "Protein Shaker", "Treadmill Mat"],
    ),
    "Home Appliances": (
        (1499, 54999),
        ["Voltas", "LG", "Whirlpool", "Godrej", "Havells", "Crompton", "Orient", "Blue Star", "IFB", "Bosch"],
        ["Split AC 1.5 Ton", "Front Load Washing Machine", "Double Door Refrigerator", "Ceiling Fan", "Water Purifier RO", "Room Heater", "Air Cooler", "Vacuum Cleaner", "Steam Iron", "Microwave Oven"],
    ),
    "Footwear & Bags": (
        (499, 9999),
        ["Bata", "Metro", "Woodland", "Campus", "Sparx", "Wildcraft", "American Tourister", "Safari", "Mochi", "Red Tape"],
        ["Running Shoes", "Leather Loafers", "Kolhapuri Chappals", "Laptop Backpack", "Cabin Trolley Bag", "Ethnic Jutti", "Trekking Sandals", "Crossbody Sling Bag", "Formal Oxford Shoes", "Gym Sack"],
    ),
}

REMARKS_BY_TYPE: dict[str, list[str]] = {
    "Support Ticket": [
        "Customer requested invoice copy for GST claim.",
        "Helped customer update delivery address before dispatch.",
        "Resolved login OTP delay issue on mobile app.",
        "Assisted with warranty registration for recent purchase.",
    ],
    "Product Inquiry": [
        "Asked about product dimensions and material quality.",
        "Inquired about EMI availability on credit card.",
        "Checked stock availability for bulk festive order.",
        "Asked whether charger is included inside the box.",
    ],
    "Complaint": [
        "Package arrived with outer box slightly damaged.",
        "Delivery delayed by 2 days due to regional weather.",
        "Received wrong size; replacement initiated.",
        "Coupon code failed to apply at checkout.",
    ],
    "Feedback": [
        "Appreciated fast same-day delivery in metro city.",
        "Positive feedback on product packaging and quality.",
        "Suggested adding regional language support in app.",
        "Rated delivery executive 5 stars for polite service.",
    ],
    "Return Request": [
        "Initiated return due to size mismatch.",
        "Pickup scheduled for tomorrow morning slot.",
        "Refund processed to original UPI account.",
        "Customer opted for instant store credit exchange.",
    ],
    "Order Follow-up": [
        "Shared live courier tracking link via WhatsApp.",
        "Confirmed expected delivery timeline with courier hub.",
        "Verified Cash on Delivery confirmation call.",
        "Updated customer on out-for-delivery status.",
    ],
    "Loyalty Inquiry": [
        "Explained reward points redemption on next order.",
        "Checked eligibility for VIP free express shipping.",
        "Shared festive cashback offer details.",
        "Assisted with membership tier upgrade query.",
    ],
}


def random_date(rng: random.Random, start: date, end: date) -> date:
    """Return a random date between start and end inclusive."""
    delta_days = (end - start).days
    return start + timedelta(days=rng.randint(0, max(delta_days, 0)))


def messy_case(rng: random.Random, value: str) -> str:
    """Apply realistic inconsistent capitalisation."""
    mode = rng.choice(["lower", "upper", "weird", "title"])
    if mode == "lower":
        return value.lower()
    if mode == "upper":
        return value.upper()
    if mode == "weird":
        return "".join(ch.upper() if i % 2 else ch.lower() for i, ch in enumerate(value))
    return value.title()


def add_extra_spaces(rng: random.Random, value: str) -> str:
    """Inject leading, trailing, or double internal spaces."""
    mode = rng.choice(["leading", "trailing", "both", "double"])
    if mode == "leading":
        return f"  {value}"
    if mode == "trailing":
        return f"{value}  "
    if mode == "both":
        return f" {value}   "
    if " " in value:
        return value.replace(" ", "  ", 1)
    return f" {value} "


def corrupt_email(rng: random.Random, email: str) -> str:
    """Generate realistic malformed email formats."""
    local, _, domain = email.partition("@")
    mode = rng.choice(["no_at", "no_tld", "space", "double_dot", "double_at"])
    if mode == "no_at":
        return f"{local}.{domain}"
    if mode == "no_tld":
        return f"{local}@{domain.split('.')[0]}"
    if mode == "space":
        return f"{local} @{domain}"
    if mode == "double_dot":
        return f"{local}..1@{domain}"
    return f"{local}@@{domain}"


def corrupt_phone(rng: random.Random, phone: str) -> str:
    """Generate realistic invalid or non-standard Indian phone numbers."""
    digits = phone.replace("+91", "")
    mode = rng.choice(["no_cc", "zero_prefix", "short", "hyphens", "bad_start", "letters"])
    if mode == "no_cc":
        return digits
    if mode == "zero_prefix":
        return f"0{digits}"
    if mode == "short":
        return f"+91{digits[:7]}"
    if mode == "hyphens":
        return f"+91-{digits[:5]}-{digits[5:]}"
    if mode == "bad_start":
        return f"+91{rng.choice(['1', '2', '3', '4', '5'])}{digits[1:]}"
    return f"+91{digits[:8]}XX"


def generate_customers(rng: random.Random, base_count: int = 5050, dup_count: int = 200) -> list[dict[str, object]]:
    """Generate synthetic Indian customers covering all 36 States & UTs with realistic raw issues."""
    states = list(INDIA_LOCATIONS.keys())
    customers: list[dict[str, object]] = []
    used_emails: set[str] = set()

    start_reg = date(2020, 1, 1)
    end_reg = date(2026, 11, 30)

    for idx in range(1, base_count + 1):
        # Guarantee every state & UT is well represented, then distribute realistically
        if idx <= len(states) * 40:
            state = states[(idx - 1) % len(states)]
        else:
            state = rng.choice(states)

        city, base_pin = rng.choice(INDIA_LOCATIONS[state])
        pincode = str(base_pin + rng.randint(0, 35))

        gender = rng.choices(
            ["Male", "Female", "Non-Binary", "Prefer Not to Say"],
            weights=[0.49, 0.47, 0.02, 0.02],
        )[0]

        if gender == "Male":
            first_name = rng.choice(MALE_FIRST_NAMES)
        elif gender == "Female":
            first_name = rng.choice(FEMALE_FIRST_NAMES)
        else:
            first_name = rng.choice(NEUTRAL_FIRST_NAMES + MALE_FIRST_NAMES[:15] + FEMALE_FIRST_NAMES[:15])

        last_name = rng.choice(LAST_NAMES)
        age = rng.choices(
            [rng.randint(18, 25), rng.randint(26, 35), rng.randint(36, 50), rng.randint(51, 72)],
            weights=[0.24, 0.38, 0.26, 0.12],
        )[0]

        domain = rng.choice(EMAIL_DOMAINS)
        base_local = f"{first_name.lower()}.{last_name.lower()}{rng.randint(1, 9999)}"
        email = f"{base_local}@{domain}"
        while email in used_emails:
            email = f"{first_name.lower()}.{last_name.lower()}{rng.randint(10000, 99999)}@{domain}"
        used_emails.add(email)

        first_digit = rng.choice(["6", "7", "8", "9"])
        phone = f"+91{first_digit}{''.join(str(rng.randint(0, 9)) for _ in range(9))}"
        reg_date = random_date(rng, start_reg, end_reg)
        segment = rng.choices(CUSTOMER_SEGMENTS, weights=SEGMENT_WEIGHTS)[0]

        customers.append({
            "customer_id": idx,
            "first_name": first_name,
            "last_name": last_name,
            "gender": gender,
            "age": str(age),
            "email": email,
            "phone": phone,
            "state": state,
            "city": city,
            "pincode": pincode,
            "registration_date": reg_date.isoformat(),
            "customer_segment": segment,
            "_reg_date_obj": reg_date,
        })

    # Inject duplicate customer records (~200):
    # - 120 duplicate profiles (same customer with a new customer_id, slight formatting drift)
    # - 80 exact/near-duplicate customer_id rows
    next_id = base_count + 1
    duplicate_rows: list[dict[str, object]] = []
    sample_sources = rng.sample(customers, dup_count)
    for i, src in enumerate(sample_sources):
        dup = dict(src)
        if i < 120:
            dup["customer_id"] = next_id
            next_id += 1
            dup["first_name"] = messy_case(rng, str(dup["first_name"]))
            dup["city"] = add_extra_spaces(rng, str(dup["city"]))
        else:
            # Exact/near duplicate keeping same customer_id
            dup["email"] = str(dup["email"]).upper()
        duplicate_rows.append(dup)

    customers.extend(duplicate_rows)

    # Inject realistic raw data quality issues across ~12-15% of rows (without breaking customer_id generation)
    for row in customers:
        if rng.random() < 0.035:
            row["first_name"] = add_extra_spaces(rng, str(row["first_name"]))
        if rng.random() < 0.035:
            row["last_name"] = add_extra_spaces(rng, str(row["last_name"]))
        if rng.random() < 0.04:
            row["city"] = add_extra_spaces(rng, str(row["city"]))

        if rng.random() < 0.05:
            row["first_name"] = messy_case(rng, str(row["first_name"]))
        if rng.random() < 0.05:
            row["last_name"] = messy_case(rng, str(row["last_name"]))
        if rng.random() < 0.04:
            row["gender"] = messy_case(rng, str(row["gender"]))
        if rng.random() < 0.04:
            row["state"] = messy_case(rng, str(row["state"]))
        if rng.random() < 0.05:
            row["customer_segment"] = messy_case(rng, str(row["customer_segment"]))

        # Missing values
        if rng.random() < 0.025:
            row["email"] = ""
        elif rng.random() < 0.035:
            row["email"] = corrupt_email(rng, str(row["email"]))

        if rng.random() < 0.025:
            row["phone"] = ""
        elif rng.random() < 0.04:
            row["phone"] = corrupt_phone(rng, str(row["phone"]))

        if rng.random() < 0.025:
            row["age"] = ""
        if rng.random() < 0.02:
            row["gender"] = ""
        if rng.random() < 0.015:
            row["city"] = ""
        if rng.random() < 0.02:
            row["pincode"] = ""

    return customers


def generate_products(rng: random.Random, total: int = 1050) -> list[dict[str, object]]:
    """Generate synthetic Indian retail products priced in INR."""
    products: list[dict[str, object]] = []
    categories = list(PRODUCT_CATALOG_TEMPLATES.keys())
    colors_or_variants = [
        "Classic", "Pro", "Max", "Lite", "Plus", "Ultra", "Eco",
        "Black", "Blue", "Maroon", "Ivory", "Gold", "Olive", "Edition 2026",
    ]

    for pid in range(1, total + 1):
        category = categories[(pid - 1) % len(categories)]
        (min_p, max_p), brands, items = PRODUCT_CATALOG_TEMPLATES[category]
        brand = rng.choice(brands)
        item = rng.choice(items)
        variant = rng.choice(colors_or_variants)
        product_name = f"{brand} {item} - {variant} #{pid:04d}"

        # Realistic INR pricing ending in .00 or .99 or 49/99 endings
        raw_price = rng.uniform(min_p, max_p)
        rounded = max(49, int(round(raw_price / 10.0) * 10) - 1)
        price = f"{rounded:.2f}"

        # Inject subtle raw dirtiness in ~5% of products
        if rng.random() < 0.03:
            product_name = add_extra_spaces(rng, product_name)
        if rng.random() < 0.03:
            category = messy_case(rng, category)

        products.append({
            "product_id": pid,
            "product_name": product_name,
            "category": category,
            "price": price,
            "_numeric_price": float(rounded),
        })

    return products


def generate_orders_items_payments(
    rng: random.Random,
    customers: list[dict[str, object]],
    products: list[dict[str, object]],
    order_count: int = 10500,
) -> tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, object]]]:
    """Generate orders, order_items (>=15,000), and payments (>=10,000)."""
    # Use unique valid customer_ids and their registration dates
    customer_map: dict[int, date] = {}
    for c in customers:
        cid = int(c["customer_id"])
        if cid not in customer_map:
            customer_map[cid] = c["_reg_date_obj"]  # type: ignore[assignment]

    customer_ids = list(customer_map.keys())
    max_order_date = date(2026, 12, 8)

    orders: list[dict[str, object]] = []
    order_items: list[dict[str, object]] = []
    payments: list[dict[str, object]] = []

    item_id = 1
    payment_id = 1

    for oid in range(1, order_count + 1):
        cid = rng.choice(customer_ids)
        reg_date = customer_map[cid]
        order_date = random_date(rng, reg_date, max_order_date)
        order_status = rng.choices(ORDER_STATUSES, weights=ORDER_STATUS_WEIGHTS)[0]
        payment_method = rng.choices(PAYMENT_METHODS, weights=PAYMENT_METHOD_WEIGHTS)[0]

        num_items = rng.choices([1, 2, 3, 4], weights=[0.28, 0.42, 0.22, 0.08])[0]
        selected_products = rng.sample(products, num_items)

        order_total = 0.0
        for prod in selected_products:
            qty = rng.choices([1, 2, 3, 4], weights=[0.65, 0.22, 0.09, 0.04])[0]
            unit_price = float(prod["_numeric_price"])
            order_total += qty * unit_price

            order_items.append({
                "order_item_id": item_id,
                "order_id": oid,
                "product_id": prod["product_id"],
                "quantity": qty,
                "unit_price": f"{unit_price:.2f}",
            })
            item_id += 1

        # Raw data quality noise in orders
        raw_status = messy_case(rng, order_status) if rng.random() < 0.04 else order_status
        raw_pm = messy_case(rng, payment_method) if rng.random() < 0.04 else payment_method
        if rng.random() < 0.015:
            raw_pm = ""

        orders.append({
            "order_id": oid,
            "customer_id": cid,
            "order_date": order_date.isoformat(),
            "order_status": raw_status,
            "payment_method": raw_pm,
            "total_amount": f"{order_total:.2f}",
        })

        # Payment record(s) for the order
        pay_date = order_date if payment_method != "Cash on Delivery" else min(order_date + timedelta(days=rng.randint(2, 6)), max_order_date)
        if order_status in ("Completed", "Shipped"):
            pay_status = "Success"
        elif order_status == "Returned":
            pay_status = "Refunded"
        elif order_status == "Cancelled":
            pay_status = rng.choice(["Failed", "Refunded"])
        else:
            pay_status = rng.choice(["Pending", "Success"])

        # Simulate ~3.5% retry payment (an initial Failed attempt followed by current payment)
        if order_status in ("Completed", "Shipped") and rng.random() < 0.035:
            payments.append({
                "payment_id": payment_id,
                "order_id": oid,
                "payment_date": order_date.isoformat(),
                "payment_method": payment_method,
                "payment_status": "Failed",
                "amount": f"{order_total:.2f}",
            })
            payment_id += 1

        raw_pay_status = messy_case(rng, pay_status) if rng.random() < 0.03 else pay_status
        raw_pay_method = add_extra_spaces(rng, payment_method) if rng.random() < 0.025 else payment_method

        payments.append({
            "payment_id": payment_id,
            "order_id": oid,
            "payment_date": pay_date.isoformat(),
            "payment_method": raw_pay_method,
            "payment_status": raw_pay_status,
            "amount": f"{order_total:.2f}",
        })
        payment_id += 1

    return orders, order_items, payments


def generate_interactions(
    rng: random.Random,
    customers: list[dict[str, object]],
    interaction_count: int = 5500,
) -> list[dict[str, object]]:
    """Generate customer support and engagement interactions."""
    customer_map: dict[int, date] = {}
    for c in customers:
        cid = int(c["customer_id"])
        if cid not in customer_map:
            customer_map[cid] = c["_reg_date_obj"]  # type: ignore[assignment]

    customer_ids = list(customer_map.keys())
    max_date = date(2026, 12, 8)
    interactions: list[dict[str, object]] = []

    for iid in range(1, interaction_count + 1):
        cid = rng.choice(customer_ids)
        reg_date = customer_map[cid]
        int_date = random_date(rng, reg_date, max_date)
        int_type = rng.choice(INTERACTION_TYPES)
        channel = rng.choice(INTERACTION_CHANNELS)
        remarks = rng.choice(REMARKS_BY_TYPE[int_type])

        if rng.random() < 0.04:
            remarks = ""
        elif rng.random() < 0.03:
            remarks = add_extra_spaces(rng, remarks)

        if rng.random() < 0.04:
            channel = messy_case(rng, channel)

        interactions.append({
            "interaction_id": iid,
            "customer_id": cid,
            "interaction_date": int_date.isoformat(),
            "interaction_type": int_type,
            "interaction_channel": channel,
            "remarks": remarks,
        })

    return interactions


def write_csv(filename: str, fieldnames: list[str], rows: list[dict[str, object]]) -> Path:
    """Write rows to data/raw/<filename> in UTF-8 without BOM."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    filepath = RAW_DATA_DIR / filename
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return filepath


def main() -> None:
    rng = random.Random(SEED)

    customers = generate_customers(rng, base_count=5050, dup_count=200)
    products = generate_products(rng, total=1050)
    orders, order_items, payments = generate_orders_items_payments(
        rng, customers, products, order_count=10500
    )
    interactions = generate_interactions(rng, customers, interaction_count=5500)

    outputs = [
        ("customers_raw.csv", [
            "customer_id", "first_name", "last_name", "gender", "age",
            "email", "phone", "state", "city", "pincode",
            "registration_date", "customer_segment",
        ], customers),
        ("products_raw.csv", [
            "product_id", "product_name", "category", "price",
        ], products),
        ("orders_raw.csv", [
            "order_id", "customer_id", "order_date", "order_status",
            "payment_method", "total_amount",
        ], orders),
        ("order_items_raw.csv", [
            "order_item_id", "order_id", "product_id", "quantity", "unit_price",
        ], order_items),
        ("payments_raw.csv", [
            "payment_id", "order_id", "payment_date", "payment_method",
            "payment_status", "amount",
        ], payments),
        ("customer_interactions_raw.csv", [
            "interaction_id", "customer_id", "interaction_date",
            "interaction_type", "interaction_channel", "remarks",
        ], interactions),
    ]

    for fname, cols, data in outputs:
        path = write_csv(fname, cols, data)
        print(f"Generated {path.name:<32} -> {len(data):>6,} rows ({os.path.getsize(path) / 1024:,.1f} KB)")


if __name__ == "__main__":
    main()
