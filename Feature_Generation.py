"""Makes a practice set of payments. Every record is made up; no bank data is used.

About 3% of the payments are planted frauds, so the models can be measured
against a known answer. Three patterns are used:
  takeover  many login attempts, at night, away from home
  drain     a payment close to the whole balance
  spike     an amount far above what the customer usually pays
"""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
NUM = "TransactionAmount CustomerAge TransactionDuration LoginAttempts AccountBalance user_transaction_count user_avg_transaction_amount deviation_from_user_avg transaction_hour transaction_day_of_week".split()
CAT = (
    "TransactionType Location Channel CustomerOccupation user_primary_location".split()
)
EXTRA = "large log_amount off_hours is_unusual_location".split()
CITIES = """
Mumbai Delhi Bengaluru Hyderabad Ahmedabad Chennai Kolkata Pune
Jaipur Surat Lucknow Kanpur Nagpur Indore Thane Bhopal
Visakhapatnam Patna Vadodara Ghaziabad Ludhiana Agra Nashik Faridabad
Meerut Rajkot Varanasi Srinagar Aurangabad Dhanbad Amritsar Prayagraj
Ranchi Howrah Coimbatore Jabalpur Gwalior Vijayawada Jodhpur Madurai
Raipur Kota Dehradun Guwahati Chandigarh Solapur Hubballi Bareilly
Moradabad Mysuru Gurugram Aligarh Jalandhar Tiruchirappalli Bhubaneswar Salem
Warangal Guntur Bhiwandi Saharanpur Gorakhpur Bikaner Amravati Noida
Jamshedpur Bhilai Cuttack Firozabad Kochi Nellore Bhavnagar Durgapur
Asansol Rourkela Nanded Kolhapur Ajmer Akola Jamnagar Ujjain
Siliguri Jhansi Jammu Mangaluru Erode Belagavi Udaipur Haridwar
Shimla Panaji
""".split()
JOBS = ["Engineer", "Analyst", "Doctor", "Designer", "Student"]
HOURS = np.array([1, 1, 1, 1, 1, 2, 4, 6, 8, 10, 11, 11, 12, 11, 10, 10, 11, 12, 13, 13, 11, 8, 5, 2])
# What the form model looks at. Each one says something about behaviour.
SIGNALS = "times_usual share_of_balance LoginAttempts TransactionDuration off_hours away_from_home".split()


def signals(df):
    """Turn raw payments into the six columns the form model reads."""
    amount = df.TransactionAmount.clip(lower=0)
    return pd.DataFrame(
        {
            # Small payments are not a warning, so these two start at a floor.
            "times_usual": np.log(
                (amount / df.user_avg_transaction_amount.clip(lower=1)).clip(lower=1)
            ),
            "share_of_balance": (amount / df.AccountBalance.clip(lower=1)).clip(0.05, 1.5),
            "LoginAttempts": df.LoginAttempts.clip(0, 12),
            "TransactionDuration": df.TransactionDuration.clip(0, 300),
            "off_hours": (df.transaction_hour < 6).astype(int),
            "away_from_home": (df.Location != df.user_primary_location).astype(int),
        }
    ).astype(float)[SIGNALS]


def generate():
    rng = np.random.default_rng(129)
    records = []
    for i in range(3600):
        a = i % 360
        city = CITIES[a % 90]
        place = str(rng.choice(CITIES)) if rng.random() < 0.12 else city
        mean = 220 + (a * 67) % 2400
        amount = mean * rng.lognormal(-0.12, 0.5)
        hour = int(rng.choice(24, p=HOURS / HOURS.sum()))
        balance = rng.uniform(8, 60) * mean
        duration = rng.gamma(5, 9)
        logins = 1 + rng.poisson(0.25)
        fraud = rng.random() < 0.03
        if fraud:
            pattern = rng.choice(["takeover", "drain", "spike"])
            if pattern == "takeover":
                logins = 4 + rng.poisson(2)
                hour = int(rng.integers(0, 6))
                place = str(rng.choice([c for c in CITIES if c != city]))
                amount = mean * rng.uniform(1.5, 5)
            elif pattern == "drain":
                amount = balance * rng.uniform(0.7, 0.99)
                duration = rng.uniform(3, 15)
            else:
                amount = mean * rng.uniform(5, 14)
                logins += rng.integers(0, 3)
        amount = round(float(amount), 2)
        records.append(
            [
                f"DEMO-{i:05}",
                f"ACC-{a:04}",
                amount,
                18 + a % 65,
                round(float(duration), 1),
                int(logins),
                round(float(balance), 2),
                i // 360 + 1,
                mean,
                round(amount - mean, 2),
                hour,
                i % 7,
                rng.choice(["Debit", "Credit"]),
                place,
                rng.choice(["ATM", "Online", "Branch"]),
                JOBS[(a // 90 + i // 360) % 5],
                city,
                int(amount > 5000),
                np.log1p(amount),
                int(hour < 6),
                int(place != city),
                int(fraud),
            ]
        )
    return pd.DataFrame(
        records,
        columns=["TransactionID", "AccountID"] + NUM + CAT + EXTRA + ["planted_fraud"],
    )


if __name__ == "__main__":
    generate().to_csv(ROOT / "bank_transactions_featured.csv", index=False)
