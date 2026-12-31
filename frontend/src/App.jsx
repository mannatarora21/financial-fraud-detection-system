import { useCallback, useEffect, useRef, useState } from "react";
import { client } from "./client";
import PaymentForm from "./PaymentForm";
import Slip from "./Slip";
import Passbook from "./Passbook";

export default function App() {
  const [items, setItems] = useState(null);
  const [offline, setOffline] = useState(false);
  const [result, setResult] = useState(null);
  const [waiting, setWaiting] = useState(false);
  const [error, setError] = useState("");
  const slip = useRef(null);

  const load = useCallback(async () => {
    try {
      const { data } = await client.get("/transactions/history");
      setItems(data);
      setOffline(false);
    } catch {
      setOffline(true);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function check(payment) {
    setWaiting(true);
    setError("");
    try {
      const { data } = await client.post("/transactions/score", payment);
      setResult({ ...data, payment });
      if (window.matchMedia?.("(max-width: 899px)").matches)
        slip.current?.scrollIntoView({ block: "start" });
      load();
    } catch (e) {
      setError(
        e.response?.status === 422
          ? "Some details are missing or not valid. Please check the form."
          : "Could not reach the server. Start it, then try again.",
      );
    } finally {
      setWaiting(false);
    }
  }

  return (
    <>
      <header className="top">
        <a className="brand" href="#check">
          <img src={import.meta.env.BASE_URL + "slip.svg"} alt="" width="30" height="30" />
          Financial Fraud Detection System
        </a>
        <a href="#passbook">Passbook</a>
      </header>
      <main>
        <div className="desk" id="check">
          <PaymentForm onCheck={check} waiting={waiting} error={error} />
          <div className="slip-side" ref={slip} aria-live="polite">
            <Slip result={result} />
          </div>
        </div>
        <Passbook items={items} offline={offline} onRetry={load} />
      </main>
      <footer>
        <p>
          All payments here are made up. This is a student project, not a bank
          tool.
          {import.meta.env.MODE === "demo" &&
            " This online demo keeps your payments only in this browser tab."}
        </p>
        <a href="https://github.com/mannatarora21">Mannat Arora</a>
      </footer>
    </>
  );
}
