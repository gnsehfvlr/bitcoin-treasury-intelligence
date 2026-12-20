export const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type Source = { url: string; title: string; publisher: string; type: string; checked_at: string };
export type Company = {
  id: number; name: string; ticker: string; exchange: string | null; country: string;
  industry: string; company_type: string; website: string | null; ir_url: string | null;
  regulator_id: string | null; btc_holdings: string | null; holdings_as_of: string | null;
  holdings_known_at: string | null; holdings_note: string | null; cost_usd: string | null;
  average_acquisition_price_usd: string | null; btc_asset_value_usd: string | null;
  unrealized_pnl_usd: string | null; unrealized_roi: string | null; supply_share: string | null;
  shares_outstanding: string | null; diluted_shares: string | null; shares_as_of: string | null;
  btc_per_share: string | null; sats_per_share: string | null; market_cap_usd: string | null;
  enterprise_value_usd: string | null; equity_mnav: string | null; ev_mnav: string | null;
  cash_usd: string | null; debt_usd: string | null; debt_to_btc_value: string | null;
  source: Source | null; confidence: string | null; btc_price_as_of: string | null;
  holdings_history?: { as_of: string; known_at: string; btc: string; source_url: string }[];
  events?: Event[]; wallets?: Wallet[]; insight?: { method: string; facts: string[]; source_url: string | null };
};
export type Event = { id: number; company: string; ticker: string; kind: string; period_start: string | null; period_end: string | null; announced_at: string; btc: string | null; resulting_btc: string | null; note: string | null; source_url: string };
export type Wallet = { address: string; attribution: string; custodian: string | null; confirmed_sats: number | null; source_url: string };
export type Overview = { tracked_companies: number; companies_with_holdings: number; total_btc: string; total_value_usd: string | null; share_of_supply: string; btc_price_usd: string | null; btc_price_as_of: string | null; btc_price_stale: boolean; btc_price_source: string | null; companies: Company[]; scope_note: string };
export type Graph = { nodes: { id: string; label: string; type: string; ticker?: string }[]; edges: { id: string; source: string; target: string; type: string; evidence_url: string | null; as_of: string | null; confidence: string; btc?: string }[] };

export async function getJSON<T>(path: string): Promise<T> {
  const response = await fetch(`${API}${path}`, { cache: "no-store" });
  if (!response.ok) throw new Error(`API returned ${response.status}`);
  return response.json() as Promise<T>;
}
export function n(value: string | null | undefined, maximumFractionDigits = 0) {
  if (value == null) return "N/A";
  return Number(value).toLocaleString("en-US", { maximumFractionDigits });
}
export function usd(value: string | null | undefined, compact = false) {
  if (value == null) return "N/A";
  const number = Number(value);
  return compact ? "$" + Intl.NumberFormat("en-US", { notation: "compact", maximumFractionDigits: 2 }).format(number) : "$" + n(value, 2);
}
export function percent(value: string | null | undefined) { return value == null ? "N/A" : `${(Number(value) * 100).toFixed(2)}%`; }
