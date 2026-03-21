import pandas as pd
import random
from datetime import datetime, timedelta

# ── Debit transaction templates ───────────────────────────────────────────────
debit_templates = {
    "Food & Dining": [
        "Zomato order", "Swiggy delivery", "McDonald's", "Dominos pizza",
        "Cafe Coffee Day", "Starbucks", "Restaurant bill", "Mess fees",
        "Grocery store", "Big Basket order", "Blinkit groceries",
        "chai and snacks", "canteen bill", "auto mess payment"
    ],
    "Transportation": [
        "Uber ride", "Ola cab", "Metro card recharge", "Rapido bike",
        "Petrol pump", "Bus ticket", "Auto rickshaw", "InDrive ride",
        "auto to college", "bus pass recharge"
    ],
    "Shopping": [
        "Amazon purchase", "Flipkart order", "Myntra clothes", "Ajio shopping",
        "Meesho order", "Nykaa cosmetics", "Reliance Smart", "DMart shopping"
    ],
    "Entertainment": [
        "Netflix subscription", "Spotify premium", "BookMyShow tickets",
        "Amazon Prime", "Hotstar subscription", "Disney+ renewal",
        "Gaming recharge", "YouTube Premium"
    ],
    "Education": [
        "Udemy course", "Coursera subscription", "College fees",
        "Book purchase", "Unacademy subscription", "Coding bootcamp",
        "Exam fee payment", "Library fine"
    ],
    "Health": [
        "PharmEasy order", "1mg medicines", "Apollo pharmacy",
        "Gym membership", "Doctor consultation", "Lab test payment",
        "Practo appointment", "Cult.fit subscription"
    ],
    "Bills & Utilities": [
        "Electricity bill", "Mobile recharge", "Internet bill",
        "DTH recharge", "Gas cylinder", "Water bill",
        "Jio recharge", "Airtel postpaid"
    ],
    "Transfers & Finance": [
        "UPI transfer", "Bank transfer", "EMI payment",
        "Insurance premium", "SIP investment", "Loan repayment",
        "Credit card payment", "Fixed deposit"
    ]
}

# ── Credit transaction templates ──────────────────────────────────────────────
credit_templates = {
    "Salary": [
        "Salary credited", "Monthly salary", "Salary for the month",
        "Payroll credit", "Stipend credited"
    ],
    "Refund": [
        "Amazon refund", "Flipkart refund", "Zomato refund",
        "Order refund", "Cashback credited", "Paytm cashback"
    ],
    "Transfer Received": [
        "UPI received", "Money received from friend", "NEFT credit",
        "IMPS received", "Google Pay received", "PhonePe received"
    ],
    "Interest & Investment": [
        "FD interest credited", "Savings account interest",
        "Dividend credited", "Mutual fund redemption"
    ]
}

rows = []
start_date = datetime(2024, 1, 1)

# ── Generate 500 debit transactions ──────────────────────────────────────────
for _ in range(500):
    category = random.choice(list(debit_templates.keys()))
    description = random.choice(debit_templates[category])
    amount = round(random.uniform(50, 5000), 2)
    date = start_date + timedelta(days=random.randint(0, 364))
    rows.append({
        "date": date.strftime("%Y-%m-%d"),
        "description": description,
        "amount": amount,
        "type": "debit",
        "category": category
    })

# ── Generate 50 credit transactions ──────────────────────────────────────────
for _ in range(50):
    category = random.choice(list(credit_templates.keys()))
    description = random.choice(credit_templates[category])
    if category == "Salary":
        amount = round(random.uniform(15000, 80000), 2)
    elif category == "Interest & Investment":
        amount = round(random.uniform(500, 5000), 2)
    else:
        amount = round(random.uniform(50, 2000), 2)
    date = start_date + timedelta(days=random.randint(0, 364))
    rows.append({
        "date": date.strftime("%Y-%m-%d"),
        "description": description,
        "amount": amount,
        "type": "credit",
        "category": category
    })

df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
df.to_csv("transactions.csv", index=False)

debit_count = len(df[df["type"] == "debit"])
credit_count = len(df[df["type"] == "credit"])
print(f"✅ Generated {len(df)} transactions -> transactions.csv")
print(f"   💸 Debit:  {debit_count}")
print(f"   💰 Credit: {credit_count}")
print(df.head(10))