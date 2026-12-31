import { useState } from "react";
import { rupees } from "./data";

const status = (p) =>
  p.is_fraud == null ? "Pending" : p.is_fraud ? "Hold" : "Fine";

export default function Passbook({ items, offline, onRetry }) {
  const [show, setShow] = useState("All");
  const [find, setFind] = useState("");
  const all = items ?? [];
  const rows = all.filter(
    (p) =>
      (show === "All" || status(p) === show) &&
      `${p.account_id} ${p.location}`
        .toLowerCase()
        .includes(find.trim().toLowerCase()),
  );
  const count = (s) =>
    s === "All" ? all.length : all.filter((p) => status(p) === s).length;

  return (
    <section className="passbook" id="passbook">
      <div className="passbook-top">
        <h2>Passbook</h2>
        <div className="tabs" role="group" aria-label="Show payments">
          {["All", "Hold", "Fine", "Pending"].map((s) => (
            <button key={s} aria-pressed={show === s} onClick={() => setShow(s)}>
              {s} <b>{count(s)}</b>
            </button>
          ))}
        </div>
        <input
          type="search"
          aria-label="Find an account or city"
          placeholder="Account or city"
          value={find}
          onChange={(e) => setFind(e.target.value)}
        />
      </div>
      {offline && (
        <p role="alert">
          Could not load the passbook. <button onClick={onRetry}>Try again</button>
        </p>
      )}
      {rows.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>No.</th>
              <th>Account</th>
              <th>Place and time</th>
              <th className="right">Amount</th>
              <th>Result</th>
              <th>Main reason</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((p) => (
              <tr key={p.id} className={status(p)}>
                <td className="no">{p.id}</td>
                <td className="account">{p.account_id}</td>
                <td className="place">
                  {p.location}
                  <small>
                    {new Date(p.event_time).toLocaleString("en-IN", {
                      day: "numeric",
                      month: "short",
                      hour: "numeric",
                      minute: "2-digit",
                    })}
                  </small>
                </td>
                <td className="right money">{rupees(p.amount)}</td>
                <td className="result">
                  <mark>{status(p)}</mark>
                </td>
                <td className="reason">
                  {p.reasons?.[0] ?? (p.is_fraud == null ? "Not checked yet" : "Nothing unusual")}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {items && !rows.length && !offline && (
        <p className="empty">
          {all.length
            ? "No payment matches this."
            : "No payments yet. Check one and it will be written here."}
        </p>
      )}
    </section>
  );
}
