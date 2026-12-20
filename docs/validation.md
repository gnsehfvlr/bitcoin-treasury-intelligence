# Validation log

Validation date: 2026-12-21 KST (2026-12-20 UTC). This is a **research preview**, not the requested ten-company financial validation. Four companies have source-linked holdings. Three live integration tests passed; the SEC probe was skipped because a real `SEC_USER_AGENT` was not configured and direct SEC requests returned 403 in this environment.

| Company | Source metric and as-of | Platform value | Reference | Difference | Status |
| --- | --- | ---: | ---: | ---: | --- |
| [Strategy](https://www.strategy.com/ledger) | BTC 2026-12-13 | 853,500 | 853,500 | 0 | Official dashboard reviewed; runtime direct fetch 403 |
| Strategy | Aggregate acquisition cost | $64,347m | $64,347m | $0 | Official ledger, same reporting row |
| [MARA](https://ir.mara.com/sec-filings/all-sec-filings/content/0001507605-26-000028/mara-20260930.htm) | BTC 2026-09-30 | 34,012 | 34,012 | 0 | Official 10-Q parsed live, passed |
| [Metaplanet](https://metaplanet.jp/disclosure-pdf/140120261005546274.pdf) | Consolidated BTC 2026-09-30 | 44,000 | 44,000 | 0 | Official PDF reviewed; later subsidiary definition noted |
| [Tesla](https://ir.tesla.com/_flysystem/s3/sec/000162828026066775/tsla-20260930-gen.pdf) | BTC 2026-09-30 | 11,509 | 11,509 | 0 | Official 10-Q reviewed |
| Tesla | Portfolio acquisition cost | $386m | $386m | $0 | Official 10-Q reviewed |
| Tesla | Basic shares 2026-09-30 | 3,953m | 3,953m | 0 | Official 10-Q reviewed |
| Strategy | Basic shares 2026-12-06 | 434.276m | 434.276m | 0 | Official shares dashboard reviewed |

Hand-computed checks: Tesla average acquisition price = 386,000,000 / 11,509; Tesla BTC per share = 11,509 / 3,953,000,000; Strategy average acquisition price = 64,347,000,000 / 853,500 ≈ $75,392. The test suite verifies these formulas independently with Decimal values. mNAV cannot be validated because this deployment has no licensed, timestamp-aligned market capitalization. MARA and Metaplanet full portfolio acquisition cost are N/A. No company wallet meets the evidence gate; on-chain attribution validation is pending.

The dashboard's 943,021 BTC is the arithmetic sum of four **different dated** company snapshots, not a synchronized or worldwide balance. The live BTC price is independently checked for a positive USD value and a timestamp no older than one day. The price provider and its timestamp are displayed in the UI. Earlier Strategy history is retrospective, with `known_at` set to the review date to prevent false point-in-time claims.

A non-company mainnet address was used to validate the UTXO adapter against independent explorers on 2026-12-21: `bc1qtm7ye0wm085hhv88japwkalmwkt3amec5z9c7a3unv05tfg6y2pstr3xfz` returned 13,213,485,644 confirmed satoshis from both [Mempool.space](https://mempool.space/address/bc1qtm7ye0wm085hhv88japwkalmwkt3amec5z9c7a3unv05tfg6y2pstr3xfz) and [Blockstream](https://blockstream.info/address/bc1qtm7ye0wm085hhv88japwkalmwkt3amec5z9c7a3unv05tfg6y2pstr3xfz) at the test time. This does **not** validate any corporate wallet attribution, and the balance may change.

## Outstanding verification

1. Expand to at least ten companies with primary disclosures and independently reconciled holdings, cost, shares, debt, and market capitalization.
2. Configure an authorized equity market data provider, then validate mNAV and EV mNAV at matched timestamps.
3. Add an independently evidenced corporate address before claiming company on-chain coverage.
4. Validate SEC Company Facts from a deployment with a real contact User-Agent and permitted access.
5. Add disclosure revision monitoring and compare later amendments to the original filing.
