"""Score one payment and say why."""

import joblib, numpy as np, pandas as pd
from Feature_Generation import ROOT, SIGNALS, signals

saved = joblib.load(ROOT / "iso_forest_model.pkl")
forest, typical, scores = saved["forest"], saved["typical"], saved["scores"]


def times(value):
    return f"{value:.0f}" if value >= 10 else f"{value:.1f}".rstrip("0").rstrip(".")


def explain(name, p):
    """One plain sentence about a signal, or None if it is not unusual."""
    amount, usual = p["TransactionAmount"], max(p["user_avg_transaction_amount"], 1)
    balance = max(p["AccountBalance"], 1)
    if name == "times_usual" and amount / usual >= 2:
        return f"The amount is {times(amount / usual)} times what this customer usually pays."
    if name == "share_of_balance" and amount / balance >= 0.4:
        if amount > balance:
            return "The amount is more than the account balance."
        return f"It uses {amount / balance:.0%} of the account balance."
    if name == "LoginAttempts" and p["LoginAttempts"] >= 3:
        return f"It took {p['LoginAttempts']} login attempts."
    if name == "TransactionDuration" and p["TransactionDuration"] < 15:
        return f"It was finished in {p['TransactionDuration']:g} seconds, faster than most."
    if name == "TransactionDuration" and p["TransactionDuration"] > 120:
        return f"It took {p['TransactionDuration']:g} seconds, slower than most."
    if name == "off_hours" and p["transaction_hour"] < 6:
        return f"It was made at {p['transaction_hour'] or 12} am."
    if name == "away_from_home" and p["Location"] != p["user_primary_location"]:
        return f"It came from {p['Location']}, but the customer lives in {p['user_primary_location']}."
    return None


def score(payment):
    row = signals(pd.DataFrame([payment]))
    normal = pd.DataFrame([typical])[SIGNALS]
    # Row 0 is the payment and row 1 is a normal one. Each other row is the
    # normal payment with one signal copied in, so the rise in score shows how
    # strange that signal is by itself.
    rows = pd.concat([row] + [normal] * (len(SIGNALS) + 1), ignore_index=True)
    for i, name in enumerate(SIGNALS, 2):
        rows.loc[i, name] = row.loc[0, name]
    values = -forest.decision_function(rows)
    value = float(values[0])
    rise = values[2:] - values[1]
    reasons = []
    for i in np.argsort(-rise):
        text = explain(SIGNALS[i], payment)
        if text and rise[i] > 0.002:
            reasons.append(text)
    return dict(
        anomaly_score=value,
        is_fraud=value > 0,
        risk=int(round(100 * np.searchsorted(scores, value) / len(scores))),
        reasons=reasons,
    )
