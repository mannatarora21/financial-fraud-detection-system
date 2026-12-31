import { useState } from "react";
import { cities, clock, complete, days, examples, start } from "./data";

export default function PaymentForm({ onCheck, waiting, error }) {
  const [form, setForm] = useState(start);
  const [picked, setPicked] = useState(examples[0].name);
  const set = (name, value) => {
    setForm((f) => ({ ...f, [name]: value }));
    setPicked("");
  };

  const number = (name, label, props = {}) => (
    <label className={props.rupee ? "rupee" : undefined}>
      <span>{label}</span>
      <input
        type="number"
        inputMode="decimal"
        required
        min={props.min ?? 0}
        max={props.max}
        step={props.step ?? "any"}
        value={form[name]}
        onChange={(e) =>
          set(name, e.target.value === "" ? "" : Number(e.target.value))
        }
      />
    </label>
  );
  const choice = (name, label, options) => (
    <label>
      <span>{label}</span>
      <select value={form[name]} onChange={(e) => set(name, e.target.value)}>
        {options.map((o) => (
          <option key={o}>{o}</option>
        ))}
      </select>
    </label>
  );

  return (
    <form
      className="form"
      onSubmit={(e) => {
        e.preventDefault();
        onCheck(complete(form));
      }}
    >
      <h1>Does this payment look right?</h1>
      <div className="examples" role="group" aria-label="Fill in an example">
        {examples.map((x) => (
          <button
            type="button"
            key={x.name}
            aria-pressed={picked === x.name}
            onClick={() => {
              setForm({ ...start, ...x.values });
              setPicked(x.name);
            }}
          >
            {x.name}
          </button>
        ))}
      </div>

      <fieldset>
        <legend>The payment</legend>
        <div className="big">
          {number("TransactionAmount", "Amount", { rupee: true, min: 1 })}
        </div>
        {choice("Location", "Paid from", cities)}
        <label>
          <span>Time</span>
          <select
            value={form.transaction_hour}
            onChange={(e) => set("transaction_hour", Number(e.target.value))}
          >
            {Array.from({ length: 24 }, (_, h) => (
              <option key={h} value={h}>
                {clock(h)}
              </option>
            ))}
          </select>
        </label>
        {number("LoginAttempts", "Login attempts", { min: 1, step: 1 })}
        {number("TransactionDuration", "Seconds taken")}
      </fieldset>

      <fieldset>
        <legend>The customer</legend>
        {number("user_avg_transaction_amount", "Usually pays", {
          rupee: true,
          min: 1,
        })}
        {number("AccountBalance", "Balance", { rupee: true })}
        {choice("user_primary_location", "Lives in", cities)}
        <label>
          <span>Account</span>
          <input
            required
            value={form.account_id}
            onChange={(e) => set("account_id", e.target.value)}
          />
        </label>
      </fieldset>

      <details>
        <summary>More details</summary>
        <p>These are saved with the payment. They do not change the score.</p>
        <div className="extra">
          {choice("TransactionType", "Type", ["Debit", "Credit"])}
          {choice("Channel", "Channel", ["Online", "ATM", "Branch"])}
          <label>
            <span>Day</span>
            <select
              value={form.transaction_day_of_week}
              onChange={(e) =>
                set("transaction_day_of_week", Number(e.target.value))
              }
            >
              {days.map((d, i) => (
                <option key={d} value={i}>
                  {d}
                </option>
              ))}
            </select>
          </label>
          {number("CustomerAge", "Age", { min: 18, max: 120, step: 1 })}
          {choice("CustomerOccupation", "Work", [
            "Designer",
            "Engineer",
            "Analyst",
            "Doctor",
            "Student",
          ])}
          {number("user_transaction_count", "Past payments", { step: 1 })}
        </div>
      </details>

      {error && <p role="alert">{error}</p>}
      <button className="go" disabled={waiting}>
        {waiting ? "Checking" : "Check payment"}
      </button>
    </form>
  );
}
