// The same scoring as app/scoring.py, for the online demo.
import model from "./model.json";

const log1p = Math.log1p;
const clip = (x, low, high = Infinity) => Math.min(Math.max(x, low), high);

function signals(p) {
  const amount = Math.max(p.TransactionAmount, 0);
  return {
    times_usual: Math.log(
      Math.max(amount / Math.max(p.user_avg_transaction_amount, 1), 1),
    ),
    share_of_balance: clip(amount / Math.max(p.AccountBalance, 1), 0.05, 1.5),
    LoginAttempts: clip(p.LoginAttempts, 0, 12),
    TransactionDuration: clip(p.TransactionDuration, 0, 300),
    off_hours: p.transaction_hour < 6 ? 1 : 0,
    away_from_home: p.Location === p.user_primary_location ? 0 : 1,
  };
}

function strangeness(row) {
  const x = model.signals.map((s) => Math.fround(row[s]));
  let total = 0;
  for (const tree of model.trees) {
    let node = tree[0];
    while (Array.isArray(node))
      node = tree[x[node[0]] <= node[1] ? node[2] : node[3]];
    total += node;
  }
  return 2 ** (-total / model.scale) + model.offset;
}

const times = (n) => (n >= 10 ? n.toFixed(0) : String(Number(n.toFixed(1))));

function explain(name, p) {
  const amount = p.TransactionAmount;
  const ratio = amount / Math.max(p.user_avg_transaction_amount, 1);
  const share = amount / Math.max(p.AccountBalance, 1);
  if (name === "times_usual" && ratio >= 2)
    return `The amount is ${times(ratio)} times what this customer usually pays.`;
  if (name === "share_of_balance" && share >= 0.4)
    return share > 1
      ? "The amount is more than the account balance."
      : `It uses ${(share * 100).toFixed(0)}% of the account balance.`;
  if (name === "LoginAttempts" && p.LoginAttempts >= 3)
    return `It took ${p.LoginAttempts} login attempts.`;
  if (name === "TransactionDuration" && p.TransactionDuration < 15)
    return `It was finished in ${p.TransactionDuration} seconds, faster than most.`;
  if (name === "TransactionDuration" && p.TransactionDuration > 120)
    return `It took ${p.TransactionDuration} seconds, slower than most.`;
  if (name === "off_hours" && p.transaction_hour < 6)
    return `It was made at ${p.transaction_hour || 12} am.`;
  if (name === "away_from_home" && p.Location !== p.user_primary_location)
    return `It came from ${p.Location}, but the customer lives in ${p.user_primary_location}.`;
  return null;
}

export function score(payment) {
  const row = signals(payment);
  const value = strangeness(row);
  const normal = strangeness(model.typical);
  const reasons = model.signals
    .map((s) => ({
      rise: strangeness({ ...model.typical, [s]: row[s] }) - normal,
      text: explain(s, payment),
    }))
    .filter((r) => r.text && r.rise > 0.002)
    .sort((a, b) => b.rise - a.rise)
    .map((r) => r.text);
  const below = model.scores.filter((s) => s < value).length;
  return {
    anomaly_score: value,
    is_fraud: value > 0,
    risk: Math.round((100 * below) / model.scores.length),
    reasons,
  };
}
