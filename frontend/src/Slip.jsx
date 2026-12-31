import { clock, rupees } from "./data";

export default function Slip({ result }) {
  if (!result)
    return (
      <div className="slip blank">
        <h2>The answer prints here</h2>
        <p>Pick an example or type your own payment, then check it.</p>
      </div>
    );
  const { payment: p, is_fraud, risk, reasons } = result;
  return (
    <article className={"slip " + (is_fraud ? "held" : "clear")} key={result.id}>
      <p className="slip-no">Payment {result.id}</p>
      <p className="amount">{rupees(p.TransactionAmount)}</p>
      <p className="where">
        {p.Location}, {clock(p.transaction_hour)}
      </p>
      <strong className="stamp">{is_fraud ? "Hold it" : "Looks fine"}</strong>

      <div
        className="meter"
        role="img"
        aria-label={`Stranger than ${risk} out of 100 practice payments`}
      >
        <i style={{ left: risk + "%" }} />
      </div>
      <p className="meter-text">
        Stranger than <b>{risk}%</b> of the practice payments
      </p>

      <h2>{!reasons.length ? "Nothing unusual found" : is_fraud ? "Why" : "Worth noticing"}</h2>
      {reasons.length > 0 ? (
        <ol>
          {reasons.map((r) => (
            <li key={r}>{r}</li>
          ))}
        </ol>
      ) : (
        <p>
          {is_fraud
            ? "No single detail stands out, but together they are rare."
            : "The amount, place, time and logins fit this customer."}
        </p>
      )}
      {is_fraud && (
        <p className="next">
          A person should call the customer before it goes through.
        </p>
      )}
    </article>
  );
}
