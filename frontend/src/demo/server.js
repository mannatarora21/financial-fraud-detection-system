// Stands in for the server in the online demo. Nothing leaves this browser tab.
import { complete, examples, start } from "../data";
import { score } from "./score";

const KEY = "fraud-demo";
let items;

function save() {
  try {
    sessionStorage.setItem(KEY, JSON.stringify(items));
  } catch {
    // Private windows can refuse storage. The list then lasts until a refresh.
  }
}

function add(payment, minutesAgo = 0) {
  const result = score(payment);
  const id = (items[0]?.id ?? 0) + 1;
  items.unshift({
    ...result,
    id,
    account_id: payment.account_id,
    amount: payment.TransactionAmount,
    location: payment.Location,
    event_time: new Date(Date.now() - minutesAgo * 60000).toISOString(),
  });
  return { ...result, id };
}

function open() {
  if (items) return;
  try {
    items = JSON.parse(sessionStorage.getItem(KEY));
  } catch {
    items = null;
  }
  if (items) return;
  items = [];
  examples.forEach((x, i) =>
    add(complete({ ...start, ...x.values }), 40 - i * 12),
  );
  save();
}

export default async function server(config) {
  open();
  let data = items;
  if (config.url === "/transactions/score") {
    data = add(JSON.parse(config.data));
    save();
  }
  return { data: structuredClone(data), status: 200, statusText: "OK", headers: {}, config };
}
