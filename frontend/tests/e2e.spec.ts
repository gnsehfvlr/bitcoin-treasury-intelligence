import { expect, test } from "@playwright/test";
import path from "node:path";

const shots = path.resolve(process.cwd(), "../docs/screenshots");

test("overview displays real sourced data and working navigation", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("/");
  await expect(page.getByText("Global Treasury Dashboard")).toBeVisible();
  await expect(page.getByText("Strategy Inc").first()).toBeVisible();
  await expect(page.getByText("943,021").first()).toBeVisible();
  await expect(page.locator("canvas").first()).toBeVisible();
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(shots, "overview.png"), fullPage: true });
  expect(errors).toEqual([]);
});

test("company search, detail, source and report", async ({ page, request }) => {
  await page.goto("/companies");
  await expect(page.getByText("Company Explorer")).toBeVisible();
  await page.getByPlaceholder("Search name or ticker").fill("Tesla");
  await expect(page.getByText("Tesla, Inc.")).toBeVisible();
  await expect(page.getByText("Strategy Inc")).toHaveCount(0);
  await page.getByPlaceholder("Search name or ticker").fill("");
  await page.screenshot({ path: path.join(shots, "companies.png"), fullPage: true });
  await page.getByText("Tesla, Inc.").click();
  await expect(page.getByText("Company Intelligence / TSLA")).toBeVisible();
  await expect(page.getByText("11,509 BTC", { exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Tesla / SEC" })).toBeVisible();
  await page.screenshot({ path: path.join(shots, "company.png"), fullPage: true });
  await page.goto("/companies/MSTR");
  await expect(page.getByText("BTC Holdings History")).toBeVisible();
  await expect(page.locator("canvas").first()).toBeVisible();
  await page.screenshot({ path: path.join(shots, "history.png"), fullPage: true });
  const pdf = await request.get("http://localhost:8000/api/companies/TSLA/report?format=pdf");
  expect(pdf.ok()).toBeTruthy();
  expect(pdf.headers()["content-type"]).toContain("application/pdf");
});

test("comparison and treasury activity", async ({ page }) => {
  await page.goto("/compare");
  await expect(page.getByText("Company Comparison").first()).toBeVisible();
  await expect(page.getByText("Comparable Metrics")).toBeVisible();
  await page.screenshot({ path: path.join(shots, "comparison.png"), fullPage: true });
  await page.goto("/activity");
  await expect(page.getByText("Treasury Activity").first()).toBeVisible();
  await expect(page.getByText("Verified Events")).toBeVisible();
});

test("wallet, graph and scenario show evidence limits", async ({ page }) => {
  await page.goto("/wallets");
  await expect(page.getByText("0 VERIFIED ADDRESSES")).toBeVisible();
  await page.screenshot({ path: path.join(shots, "wallets.png"), fullPage: true });
  await page.goto("/graph");
  await expect(page.getByText("Knowledge Graph").first()).toBeVisible();
  await expect(page.getByRole("img", { name: "Interactive evidence graph" })).toBeVisible();
  await page.screenshot({ path: path.join(shots, "graph.png"), fullPage: true });
  await page.getByRole("textbox", { name: "Search graph nodes" }).fill("Tesla");
  await page.goto("/simulator");
  await expect(page.getByText("BTC Price Scenario Simulator")).toBeVisible();
  await page.getByRole("button", { name: "Calculate scenario" }).click();
  await expect(page.getByText("BTC asset value", { exact: true }).first()).toBeVisible();
  await page.screenshot({ path: path.join(shots, "simulator.png"), fullPage: true });
});

test("report preview, methodology and mobile layout", async ({ page }) => {
  await page.goto("/reports");
  await expect(page.getByText("Report Preview")).toBeVisible();
  await page.screenshot({ path: path.join(shots, "report.png"), fullPage: true });
  await page.goto("/methodology");
  await expect(page.getByText("Acquisition cost and P&L")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page.getByText("Global Treasury Dashboard")).toBeVisible();
  await expect(page.locator("canvas").first()).toBeVisible();
  const width = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(width).toBeLessThanOrEqual(390);
  await page.screenshot({ path: path.join(shots, "mobile.png"), fullPage: true });
});

test("API error displays retry state", async ({ page }) => {
  await page.route("**/api/overview", (route) => route.abort());
  await page.goto("/");
  await expect(page.locator(".notice[role=alert]")).toContainText("data API is unavailable");
  await expect(page.getByRole("button", { name: "Retry" })).toBeVisible();
});

test("graph API failure preserves the sourced overview", async ({ page }) => {
  await page.route("**/api/graph", (route) => route.abort());
  await page.goto("/");
  await expect(page.getByText("Global Treasury Dashboard")).toBeVisible();
  await expect(page.getByText("943,021").first()).toBeVisible();
  await expect(page.getByRole("status")).toContainText("graph data is temporarily unavailable");
});

test("company API failure shows an actionable error", async ({ page }) => {
  await page.route("**/api/companies/TSLA", (route) => route.abort());
  await page.goto("/companies/TSLA");
  await expect(page.locator(".notice[role=alert]")).toContainText("Company data is unavailable");
  await expect(page.getByRole("button", { name: "Retry" })).toBeVisible();
});
