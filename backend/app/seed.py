from decimal import Decimal
from datetime import datetime, timezone
from sqlalchemy import select
from .models import Company, Evidence, Event, Financial, Holding


COMPANIES = [
    (
        "Strategy Inc",
        "MSTR",
        "Nasdaq",
        "United States",
        "Software / Bitcoin treasury",
        "Bitcoin Treasury Company",
        "https://www.strategy.com",
        "https://www.strategy.com/press",
        "CIK0001050446",
    ),
    (
        "MARA Holdings, Inc.",
        "MARA",
        "Nasdaq",
        "United States",
        "Digital infrastructure / mining",
        "Bitcoin Mining Company",
        "https://www.mara.com",
        "https://ir.mara.com",
        "CIK0001507605",
    ),
    (
        "Metaplanet Inc.",
        "3350",
        "Tokyo Stock Exchange",
        "Japan",
        "Bitcoin treasury",
        "Bitcoin Treasury Company",
        "https://metaplanet.jp",
        "https://metaplanet.jp/en/ir",
        None,
    ),
    (
        "Tesla, Inc.",
        "TSLA",
        "Nasdaq",
        "United States",
        "Automotive / energy",
        "Public Company",
        "https://www.tesla.com",
        "https://ir.tesla.com",
        "CIK0001318605",
    ),
]

SOURCES = {
    "strategy": (
        "https://www.strategy.com/ledger",
        "Strategy",
        "Bitcoin Ledger",
        "official_dashboard",
    ),
    "shares": (
        "https://www.strategy.com/shares",
        "Strategy",
        "Shares and Bitcoin dashboard",
        "official_dashboard",
    ),
    "mara": (
        "https://ir.mara.com/sec-filings/all-sec-filings/content/0001507605-26-000028/mara-20260930.htm",
        "MARA / SEC",
        "Form 10-Q, quarter ended September 30, 2026",
        "official_filing",
    ),
    "meta": (
        "https://metaplanet.jp/disclosure-pdf/140120261005546274.pdf",
        "Metaplanet",
        "Notice of Additional Purchase of Bitcoin",
        "official_disclosure",
    ),
    "tesla": (
        "https://ir.tesla.com/_flysystem/s3/sec/000162828026066775/tsla-20260930-gen.pdf",
        "Tesla / SEC",
        "Form 10-Q, quarter ended September 30, 2026",
        "official_filing",
    ),
}


def seed(db):
    companies = {}
    for row in COMPANIES:
        company = db.scalar(select(Company).where(Company.ticker == row[1]))
        if company is None:
            company = Company(
                name=row[0],
                ticker=row[1],
                exchange=row[2],
                country=row[3],
                industry=row[4],
                company_type=row[5],
                website=row[6],
                ir_url=row[7],
                regulator_id=row[8],
            )
            db.add(company)
            db.flush()
        companies[row[1]] = company
    evidence = {}
    for key, row in SOURCES.items():
        item = db.scalar(select(Evidence).where(Evidence.url == row[0]))
        if item is None:
            item = Evidence(
                url=row[0],
                publisher=row[1],
                title=row[2],
                source_type=row[3],
                # The initial records were cataloged after review at this UTC
                # time (2026-12-21 local). A new deployment is not a recheck.
                checked_at=datetime(2026, 12, 20, 18, 39, tzinfo=timezone.utc),
            )
            db.add(item)
            db.flush()
        evidence[key] = item

    # These values were transcribed from the linked, public company disclosures.
    # Older Strategy dashboard points are retrospective and carry a 2026-12-21 known_at.
    holdings = [
        ("MSTR", "2020-12-31", "2026-12-21", "70469", None, "shares", None),
        ("MSTR", "2021-12-31", "2026-12-21", "124391", None, "shares", None),
        ("MSTR", "2022-12-31", "2026-12-21", "132500", None, "shares", None),
        ("MSTR", "2023-12-31", "2026-12-21", "189150", None, "shares", None),
        ("MSTR", "2024-12-31", "2026-12-21", "447470", None, "shares", None),
        ("MSTR", "2025-12-31", "2026-12-21", "672500", None, "shares", None),
        ("MSTR", "2026-03-31", "2026-12-21", "762099", None, "shares", None),
        ("MSTR", "2026-06-30", "2026-12-21", "846000", None, "shares", None),
        ("MSTR", "2026-09-30", "2026-12-21", "847666", None, "shares", None),
        (
            "MSTR",
            "2026-12-06",
            "2026-12-07",
            "853000",
            None,
            "strategy",
            "Company ledger; retrospective cost basis is not inferred from purchase snippets.",
        ),
        (
            "MSTR",
            "2026-12-13",
            "2026-12-14",
            "853500",
            "64347000000",
            "strategy",
            "Ledger reports $64,347 million aggregate acquisition cost and 853,500 BTC. Basic shares are dated 2026-12-06, so per-share inputs are not contemporaneous.",
        ),
        ("MARA", "2025-09-30", "2026-11-09", "52850", None, "mara", None),
        ("MARA", "2025-12-31", "2026-11-09", "53822", None, "mara", None),
        ("MARA", "2026-03-31", "2026-11-09", "35303", None, "mara", None),
        ("MARA", "2026-06-30", "2026-11-09", "35577", None, "mara", None),
        (
            "MARA",
            "2026-09-30",
            "2026-11-09",
            "34012",
            None,
            "mara",
            "Includes 19,260 BTC under a digital asset management strategy; excludes 36 BTC held by an equity method investee.",
        ),
        (
            "3350",
            "2026-09-30",
            "2026-10-05",
            "44000",
            None,
            "meta",
            "Consolidated group holdings. Subsequent subsidiary transaction changes economic-interest definitions; do not sum with subsidiary holdings.",
        ),
        (
            "TSLA",
            "2026-09-30",
            "2026-10-22",
            "11509",
            "386000000",
            "tesla",
            "Tesla describes Bitcoin as the majority of its digital assets; USD acquisition cost specifically relates to 11,509 BTC.",
        ),
    ]
    for ticker, as_of, known_at, btc, cost, source, note in holdings:
        cid = companies[ticker].id
        eid = evidence[source].id
        existing_holding = db.scalar(
            select(Holding).where(
                Holding.company_id == cid,
                Holding.as_of == as_of,
                Holding.evidence_id == eid,
            )
        )
        if not existing_holding:
            db.add(
                Holding(
                    company_id=cid,
                    as_of=as_of,
                    known_at=known_at,
                    btc=Decimal(btc),
                    cost_usd=Decimal(cost) if cost else None,
                    evidence_id=eid,
                    note=note,
                )
            )
        elif cost and existing_holding.cost_usd is None:
            existing_holding.cost_usd = Decimal(cost)
            existing_holding.note = note

    financials = [
        ("MSTR", "2026-12-06", "2026-12-21", "434276000", None, None, None, "shares"),
        ("TSLA", "2026-09-30", "2026-10-22", "3953000000", None, None, None, "tesla"),
    ]
    for ticker, as_of, known_at, shares, diluted, cash, debt, source in financials:
        cid, eid = companies[ticker].id, evidence[source].id
        if not db.scalar(
            select(Financial.id).where(
                Financial.company_id == cid,
                Financial.as_of == as_of,
                Financial.evidence_id == eid,
            )
        ):
            db.add(
                Financial(
                    company_id=cid,
                    as_of=as_of,
                    known_at=known_at,
                    shares=Decimal(shares),
                    diluted_shares=Decimal(diluted) if diluted else None,
                    cash=Decimal(cash) if cash else None,
                    debt=Decimal(debt) if debt else None,
                    evidence_id=eid,
                )
            )

    events = [
        (
            "MSTR",
            "Bitcoin Purchase",
            "2026-12-07",
            "2026-12-13",
            "2026-12-14",
            "500",
            "853500",
            "strategy",
            "Strategy ledger reports the acquisition for the prior week; individual execution dates are undisclosed.",
        ),
        (
            "MSTR",
            "Bitcoin Purchase",
            "2026-11-30",
            "2026-12-06",
            "2026-12-07",
            "500",
            "853000",
            "strategy",
            None,
        ),
        (
            "3350",
            "Bitcoin Sale",
            "2026-07-01",
            "2026-09-30",
            "2026-10-05",
            "10000",
            None,
            "meta",
            "Quarterly aggregate sale; not an individual trade.",
        ),
        (
            "3350",
            "Bitcoin Purchase",
            "2026-07-01",
            "2026-09-30",
            "2026-10-05",
            "11000",
            "44000",
            "meta",
            "Quarterly aggregate reacquisition; net increase 1,000 BTC.",
        ),
    ]
    for ticker, kind, start, end, announced, btc, resulting, source, note in events:
        fingerprint = f"{ticker}:{kind}:{start}:{end}:{source}"
        if not db.scalar(select(Event.id).where(Event.fingerprint == fingerprint)):
            db.add(
                Event(
                    company_id=companies[ticker].id,
                    kind=kind,
                    period_start=start,
                    period_end=end,
                    announced_at=announced,
                    btc=Decimal(btc),
                    resulting_btc=Decimal(resulting) if resulting else None,
                    evidence_id=evidence[source].id,
                    fingerprint=fingerprint,
                    note=note,
                )
            )
    db.commit()
