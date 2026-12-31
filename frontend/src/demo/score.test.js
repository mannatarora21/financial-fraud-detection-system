import { expect, test } from "vitest";
import checks from "./checks.json";
import { score } from "./score";

test("the browser gives the same answers as the server", () => {
  for (const { payment, result } of checks) {
    const mine = score(payment);
    expect(mine.anomaly_score).toBeCloseTo(result.anomaly_score, 5);
    expect(mine.is_fraud).toBe(result.is_fraud);
    expect(Math.abs(mine.risk - result.risk)).toBeLessThanOrEqual(1);
    expect(mine.reasons).toEqual(result.reasons);
  }
});
