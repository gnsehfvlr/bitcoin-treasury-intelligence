# Data sources and usage review

Reviewed on 2026-12-21. Recheck terms before a public deployment or commercial reuse.

| Source | Public interface | Use here | Conditions and limits |
| --- | --- | --- | --- |
| [SEC EDGAR data APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | Submissions and standard XBRL Company Facts, keyless | Optional collector, no BTC inference from standard facts | [Fair access guidance](https://www.sec.gov/about/developer-resources) limits automated users to at most 10 requests/second. Set a real contact User-Agent. This runtime received HTTP 403, so SEC live validation is pending. |
| [MARA investor relations 10-Q](https://ir.mara.com/sec-filings/all-sec-filings/content/0001507605-26-000028/mara-20260930.htm) | Public official filing HTML | 34,012 BTC as of 2026-09-30; live parser cross-check passed | Source page is linked; no bulk filing republication. |
| [Strategy Bitcoin Ledger](https://www.strategy.com/ledger) and [shares page](https://www.strategy.com/shares) | Public official dashboards | BTC history, two purchase events, and basic shares | Page was reviewed through public web access; direct requests from this runtime received HTTP 403. No access control was bypassed. |
| [Metaplanet disclosure](https://metaplanet.jp/disclosure-pdf/140120261005546274.pdf) | Official public PDF | 44,000 consolidated BTC as of 2026-09-30 and quarterly sale/reacquisition | Subsequent [subsidiary transaction](https://metaplanet.jp/disclosure-pdf/140120261204591916.pdf) changes attributable BTC definitions. Do not sum subsidiary balances independently. |
| [Tesla 10-Q](https://ir.tesla.com/_flysystem/s3/sec/000162828026066775/tsla-20260930-gen.pdf) | Official public PDF | 11,509 BTC, $386m cost and 3,953m basic shares as of 2026-09-30 | The filing says BTC is the majority of digital assets. |
| [Mempool.space REST API](https://mempool.space/docs/api/rest) | Public mainnet price, address and UTXO endpoints | BTC/USD refresh; UTXO adapter | Public endpoint can return 429. Use low request volume and retain source timestamp. |
| [Blockstream Esplora](https://github.com/Blockstream/esplora/blob/master/API.md) | Documented public explorer API | Reviewed as independent comparison option | Not yet wired into live validation. |
| [Bitcoin Core RPC](https://bitcoincore.org/en/doc/24.0.0/rpc/blockchain/scantxoutset/) | Self-hosted node RPC | Architecture option | Not implemented; no node is required for current UI. |
| [EDINET API](https://disclosure2dl.edinet-fsa.go.jp/guide/static/disclosure/download/ESE140206.pdf) | Official API with issued key | Reviewed only | Key/account required; collector not implemented. |
| [SEDAR+](https://systems.securities-administrators.ca/onlinehelp/general-help/getting-started/general-public-access/) | Public search and download | Reviewed only | [Terms](https://www.securities-administrators.ca/wp-content/uploads/2023/02/SEDAR_Terms_of_Use.pdf) constrain reuse; no automated collector here. |
| [CoinGecko](https://www.coingecko.com/en/api_terms) | Public/Demo API | Reviewed only | [Commercial display and redistribution rights](https://support.coingecko.com/articles/1043089972-what-are-the-differences-between-commercial-and-custom-licenses) vary by plan; no data is republished here. |
| [Yahoo API terms](https://legal.yahoo.com/us/en/yahoo/terms/product-atos/apitnc/index.html) | Terms-dependent | Not used | No undocumented equity quote endpoint is used for a public data product. |

The primary sources above are used as evidence links and small factual extracts. This repository does not bundle third-party document contents or vendor data dumps.
