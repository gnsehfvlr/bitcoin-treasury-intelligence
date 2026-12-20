# Financial methodology

## Data eligibility

The current universe contains four companies with explicit BTC quantities in primary disclosures. The latest reported snapshot of each company is used for the dashboard sum, even though the reporting dates differ. This sum is **not** the current global corporate BTC total. Company custody, fund client assets, and subsidiary BTC must not be double counted.

All financial computations use `Decimal`. A missing input produces N/A; zero denominators also produce N/A. We never derive a portfolio cost basis from a subset of purchase announcements.

| Metric | Formula | Required inputs | Caveat |
| --- | --- | --- | --- |
| BTC asset value | disclosed BTC × last observed BTC/USD | BTC balance, spot price | Times may differ |
| Average acquisition price | disclosed portfolio cost ÷ disclosed BTC | full portfolio cost | A transaction average is not a portfolio average |
| Unrealized P&L | BTC asset value − disclosed cost | full portfolio cost | Does not model tax or accounting fair-value entries |
| Unrealized ROI | unrealized P&L ÷ cost | positive full cost | Historical cost conventions vary |
| Share of supply | BTC ÷ 21,000,000 | BTC balance | Cap denominator, not circulating supply |
| Equity mNAV | market cap ÷ BTC asset value | aligned market cap | N/A in current deployment |
| EV mNAV | enterprise value ÷ BTC asset value | market cap, debt, cash, preferred stock | N/A in current deployment |
| Enterprise value | market cap + debt − cash + preferred stock | all four values | Other adjustments may be required |
| BTC per common share | BTC ÷ basic shares | both dated inputs | Dates can differ |
| Satoshis per share | BTC per share × 100,000,000 | BTC per share | No claim of entitlement to BTC |
| BTC yield | current BTC/share ÷ prior BTC/share − 1 | matched historic BTC and shares | Not dividend yield or investor return |
| Debt/BTC value | debt ÷ BTC asset value | debt, BTC value | No estimate if debt missing |

The scenario engine uses `(disclosed BTC + additional BTC) × assumed BTC price`. Additional BTC is assumed acquired at the scenario price, so scenario cost is disclosed cost plus additional BTC times scenario price. Treasury NAV is BTC value + cash − debt; assumed market cap is Treasury NAV × user mNAV; scenario price is market cap divided by common shares plus new shares. These are illustrative, user-controlled assumptions, not forecasts. A missing cash, debt, or shares input remains N/A.

## Time and revisions

`as_of` means the economic reporting date. `known_at` means the disclosure or confirmed availability date. Strategy's older chart values were viewed retrospectively on its current dashboard, so their `known_at` is 2026-12-21. The UI plots the stated as-of dates and does not describe the series as a point-in-time investment backtest. A future point-in-time history engine must use the `known_at` bound and preserve superseded observations.

## Wallet evidence

On-chain UTXO balances are separate from company-disclosed holdings. An address enters the company table only with official confirmation or independent corroboration. Summing confirmed UTXOs provides an observed address balance, never a company-wide treasury value. Transfers cannot independently establish a sale, purchase, or economic ownership change.
