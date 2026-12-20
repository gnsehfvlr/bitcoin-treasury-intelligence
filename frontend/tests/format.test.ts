import { describe, expect, it } from "vitest";
import { n, percent, usd } from "../lib/api";

describe("financial display values", () => {
  it("keeps unavailable data distinct from zero", () => {
    expect(n(null)).toBe("N/A");
    expect(usd(null)).toBe("N/A");
    expect(n("0")).toBe("0");
  });
  it("formats large and negative values without inventing units", () => {
    expect(n("943021.00000000")).toBe("943,021");
    expect(usd("-386000000.00", true)).toContain("-");
    expect(percent("0.0449")).toBe("4.49%");
  });
});
