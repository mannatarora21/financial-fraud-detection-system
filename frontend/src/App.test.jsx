import { afterEach, expect, test, vi } from "vitest";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { client } from "./client";
import App from "./App";

vi.mock("./client", () => ({ client: { get: vi.fn(), post: vi.fn() } }));
afterEach(() => {
  cleanup();
  vi.resetAllMocks();
});

const row = (id, extra) => ({
  id,
  account_id: "demo-00" + id,
  location: "Pune",
  amount: 100,
  event_time: "2026-12-31T10:00:00Z",
  reasons: [],
  ...extra,
});

test("checks a payment, shows the reasons and writes it in the passbook", async () => {
  client.get
    .mockResolvedValueOnce({ data: [row(1, { is_fraud: null })] })
    .mockResolvedValue({
      data: [row(2, { is_fraud: true }), row(1, { is_fraud: null })],
    });
  client.post.mockResolvedValue({
    data: { id: 2, anomaly_score: 0.1, is_fraud: true, risk: 99, reasons: ["It took 6 login attempts."] },
  });
  render(<App />);
  await screen.findByText("Not checked yet");
  fireEvent.click(screen.getByText("3 am, new city"));
  fireEvent.click(screen.getByText("Check payment"));
  expect(await screen.findByText("Hold it")).toBeTruthy();
  expect(screen.getByText("It took 6 login attempts.")).toBeTruthy();
  const sent = client.post.mock.calls[0][1];
  expect(sent.TransactionAmount).toBe(2900);
  expect(sent.deviation_from_user_avg).toBe(2200);
  expect(sent.is_unusual_location).toBe("True");
  fireEvent.click(await screen.findByRole("button", { name: "Hold 1" }));
  expect(within(screen.getByRole("table")).queryByText("demo-001")).toBeNull();
});

test("says what to do when the server is off", async () => {
  client.get.mockRejectedValue(new Error("off"));
  client.post.mockRejectedValue(new Error("off"));
  render(<App />);
  await screen.findByText("Try again");
  fireEvent.click(screen.getByText("Check payment"));
  expect(await screen.findByText(/Could not reach the server/)).toBeTruthy();
});
