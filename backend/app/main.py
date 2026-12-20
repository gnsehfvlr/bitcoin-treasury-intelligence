import asyncio
import csv
import io
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from decimal import Decimal
from html import escape
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, Field
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from .analytics import (
    D,
    SUPPLY,
    acquisition_price,
    asset_value,
    enterprise_value,
    ratio,
    simulate,
    unrealized_pnl,
)
from .db import Base, SessionLocal, engine
from .models import Company, Event, Financial, Holding, Price, Wallet
from .seed import seed
from .security import RateLimitMiddleware

logger = logging.getLogger("bti")
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)


def db_session():
    with SessionLocal() as db:
        yield db


def num(value):
    return str(value) if value is not None else None


def as_utc(value: datetime) -> datetime:
    """SQLite drops timezone offsets; stored timestamps are always UTC."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def iso_utc(value: datetime) -> str:
    return as_utc(value).isoformat().replace("+00:00", "Z")


def latest_price(db: Session):
    return db.scalar(
        select(Price).where(Price.symbol == "BTC").order_by(desc(Price.observed_at))
    )


def latest_holding(db: Session, company_id: int):
    return db.scalar(
        select(Holding)
        .where(Holding.company_id == company_id)
        .order_by(desc(Holding.as_of), desc(Holding.known_at))
    )


def latest_financial(db: Session, company_id: int):
    return db.scalar(
        select(Financial)
        .where(Financial.company_id == company_id)
        .order_by(desc(Financial.as_of))
    )


def company_view(db: Session, company: Company, price: Price | None):
    holding = latest_holding(db, company.id)
    financial = latest_financial(db, company.id)
    btc_value = asset_value(holding.btc, price.price) if holding and price else None
    average = acquisition_price(holding.cost_usd, holding.btc) if holding else None
    market_cap = None  # No licensed and timestamp-aligned equity feed is configured.
    ev = (
        enterprise_value(market_cap, financial.debt, financial.cash)
        if financial
        else None
    )
    evidence = holding.evidence if holding else None
    return {
        "id": company.id,
        "name": company.name,
        "ticker": company.ticker,
        "exchange": company.exchange,
        "country": company.country,
        "industry": company.industry,
        "company_type": company.company_type,
        "website": company.website,
        "ir_url": company.ir_url,
        "regulator_id": company.regulator_id,
        "btc_holdings": num(holding.btc) if holding else None,
        "holdings_as_of": holding.as_of if holding else None,
        "holdings_known_at": holding.known_at if holding else None,
        "holdings_note": holding.note if holding else None,
        "cost_usd": num(holding.cost_usd) if holding else None,
        "average_acquisition_price_usd": num(average),
        "btc_asset_value_usd": num(btc_value),
        "unrealized_pnl_usd": num(unrealized_pnl(btc_value, holding.cost_usd))
        if holding
        else None,
        "unrealized_roi": num(
            ratio(unrealized_pnl(btc_value, holding.cost_usd), holding.cost_usd)
        )
        if holding
        else None,
        "supply_share": num(ratio(holding.btc, SUPPLY)) if holding else None,
        "shares_outstanding": num(financial.shares) if financial else None,
        "diluted_shares": num(financial.diluted_shares) if financial else None,
        "shares_as_of": financial.as_of if financial else None,
        "btc_per_share": num(ratio(holding.btc, financial.shares))
        if holding and financial
        else None,
        "sats_per_share": num(
            ratio(holding.btc, financial.shares) * Decimal("100000000")
        )
        if holding and financial and financial.shares
        else None,
        "market_cap_usd": num(market_cap),
        "enterprise_value_usd": num(ev),
        "equity_mnav": num(ratio(market_cap, btc_value)),
        "ev_mnav": num(ratio(ev, btc_value)),
        "cash_usd": num(financial.cash) if financial else None,
        "debt_usd": num(financial.debt) if financial else None,
        "debt_to_btc_value": num(ratio(financial.debt, btc_value))
        if financial
        else None,
        "source": {
            "url": evidence.url,
            "title": evidence.title,
            "publisher": evidence.publisher,
            "type": evidence.source_type,
            "checked_at": iso_utc(evidence.checked_at),
        }
        if evidence
        else None,
        "confidence": holding.confidence if holding else None,
        "btc_price_as_of": iso_utc(price.observed_at) if price else None,
    }


async def refresh_btc_price():
    url = "https://mempool.space/api/v1/prices"
    for attempt in range(3):
        try:
            async with httpx.AsyncClient(timeout=12) as client:
                response = await client.get(url)
                response.raise_for_status()
                payload = response.json()
            usd = D(payload.get("USD"))
            timestamp = payload.get("time")
            if usd is None or usd <= 0 or not isinstance(timestamp, int):
                raise ValueError("Invalid BTC price response")
            observed = datetime.fromtimestamp(timestamp, timezone.utc)
            if abs((datetime.now(timezone.utc) - observed).total_seconds()) > 86400:
                raise ValueError("BTC price response is older than one day")
            with SessionLocal() as db:
                previous = latest_price(db)
                if (
                    previous is None
                    or as_utc(previous.observed_at) < observed
                ):
                    db.add(
                        Price(
                            symbol="BTC",
                            currency="USD",
                            price=usd,
                            observed_at=observed,
                            source_url=url,
                        )
                    )
                    db.commit()
            return
        except (httpx.HTTPError, ValueError, KeyError) as error:
            logger.warning(
                "BTC price refresh failed attempt=%s error=%s", attempt + 1, error
            )
            await asyncio.sleep(2**attempt)


async def price_loop():
    while True:
        await refresh_btc_price()
        await asyncio.sleep(900)


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
    task = asyncio.create_task(price_loop())
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title="Bitcoin Treasury Intelligence API", version="0.1.0", lifespan=lifespan
)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        x.strip()
        for x in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:3000,http://localhost:3001,http://localhost:3002,http://127.0.0.1:3000,http://127.0.0.1:3001,http://127.0.0.1:3002",
        ).split(",")
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health(db: Session = Depends(db_session)):
    price = latest_price(db)
    return {
        "status": "ok",
        "btc_price_available": bool(price),
        "time": iso_utc(datetime.now(timezone.utc)),
    }


@app.get("/api/overview")
def overview(db: Session = Depends(db_session)):
    price = latest_price(db)
    companies = db.scalars(select(Company).order_by(Company.name)).all()
    rows = [company_view(db, company, price) for company in companies]
    holdings = sum((D(row["btc_holdings"]) or Decimal(0) for row in rows), Decimal(0))
    value = asset_value(holdings, price.price) if price else None
    return {
        "tracked_companies": len(companies),
        "companies_with_holdings": sum(row["btc_holdings"] is not None for row in rows),
        "total_btc": num(holdings),
        "total_value_usd": num(value),
        "share_of_supply": num(ratio(holdings, SUPPLY)),
        "btc_price_usd": num(price.price) if price else None,
        "btc_price_as_of": iso_utc(price.observed_at) if price else None,
        "btc_price_stale": abs(
            (datetime.now(timezone.utc) - as_utc(price.observed_at)).total_seconds()
        ) > 1800 if price else True,
        "btc_price_source": price.source_url if price else None,
        "companies": sorted(
            rows, key=lambda row: D(row["btc_holdings"]) or Decimal(0), reverse=True
        ),
        "scope_note": "Sum of the latest disclosed company snapshots, which have different reporting dates. It is not a synchronized global balance or a comprehensive census.",
    }


@app.get("/api/companies")
def companies(
    q: str = Query("", max_length=100),
    country: str | None = Query(None, max_length=80),
    company_type: str | None = Query(None, max_length=100),
    db: Session = Depends(db_session),
):
    price = latest_price(db)
    rows = [
        company_view(db, c, price)
        for c in db.scalars(select(Company).order_by(Company.name)).all()
    ]
    term = q.casefold().strip()
    return [
        r
        for r in rows
        if (not term or term in r["name"].casefold() or term in r["ticker"].casefold())
        and (not country or r["country"] == country)
        and (not company_type or r["company_type"] == company_type)
    ]


@app.get("/api/companies/{ticker}")
def company(ticker: str, db: Session = Depends(db_session)):
    row = db.scalar(select(Company).where(Company.ticker == ticker.upper()))
    if not row:
        raise HTTPException(404, "Company not found")
    price = latest_price(db)
    result = company_view(db, row, price)
    history = db.scalars(
        select(Holding).where(Holding.company_id == row.id).order_by(Holding.as_of)
    ).all()
    result["holdings_history"] = [
        {
            "as_of": h.as_of,
            "known_at": h.known_at,
            "btc": num(h.btc),
            "source_url": h.evidence.url,
        }
        for h in history
    ]
    events = db.scalars(
        select(Event)
        .where(Event.company_id == row.id)
        .order_by(desc(Event.announced_at))
    ).all()
    result["events"] = [event_view(e, row) for e in events]
    result["wallets"] = [
        {
            "address": w.address,
            "attribution": w.attribution,
            "custodian": w.custodian,
            "confirmed_sats": w.confirmed_sats,
            "source_url": w.evidence.url,
        }
        for w in db.scalars(select(Wallet).where(Wallet.company_id == row.id)).all()
    ]
    result["insight"] = insight(result)
    return result


def event_view(e: Event, company: Company):
    return {
        "id": e.id,
        "company": company.name,
        "ticker": company.ticker,
        "kind": e.kind,
        "period_start": e.period_start,
        "period_end": e.period_end,
        "announced_at": e.announced_at,
        "btc": num(e.btc),
        "resulting_btc": num(e.resulting_btc),
        "note": e.note,
        "source_url": e.evidence.url,
    }


def insight(row):
    facts = []
    if row["btc_holdings"]:
        facts.append(
            f"{row['name']} disclosed {Decimal(row['btc_holdings']):,.0f} BTC as of {row['holdings_as_of']}."
        )
    if row["btc_per_share"]:
        facts.append(
            f"The share denominator is {Decimal(row['shares_outstanding']):,.0f} common shares as of {row['shares_as_of']}."
        )
    if row["equity_mnav"] is None:
        facts.append(
            "Equity mNAV is unavailable because timestamp-aligned, licensed market capitalization data is not configured."
        )
    if row["cost_usd"] is None:
        facts.append(
            "Portfolio-wide acquisition cost was not established from the cited disclosure, so unrealized P&L is N/A."
        )
    return {
        "method": "deterministic",
        "facts": facts,
        "source_url": row["source"]["url"] if row["source"] else None,
    }


@app.get("/api/activity")
def activity(db: Session = Depends(db_session)):
    events = db.scalars(
        select(Event).order_by(desc(Event.announced_at)).limit(100)
    ).all()
    return [event_view(e, db.get(Company, e.company_id)) for e in events]


@app.get("/api/graph")
def graph(db: Session = Depends(db_session)):
    nodes = [{"id": "btc", "label": "Bitcoin", "type": "Bitcoin"}]
    edges = []
    for c in db.scalars(select(Company)).all():
        cid = f"company:{c.id}"
        nodes.append(
            {"id": cid, "label": c.name, "type": "Company", "ticker": c.ticker}
        )
        holding = latest_holding(db, c.id)
        if holding:
            edges.append(
                {
                    "id": f"holding:{holding.id}",
                    "source": cid,
                    "target": "btc",
                    "type": "HOLDS_BITCOIN",
                    "evidence_url": holding.evidence.url,
                    "as_of": holding.as_of,
                    "confidence": holding.confidence,
                    "btc": num(holding.btc),
                }
            )
        country_id = f"country:{c.country}"
        if not any(n["id"] == country_id for n in nodes):
            nodes.append({"id": country_id, "label": c.country, "type": "Country"})
        edges.append(
            {
                "id": f"country:{c.id}",
                "source": cid,
                "target": country_id,
                "type": "HEADQUARTERED_IN",
                "evidence_url": c.ir_url,
                "as_of": None,
                "confidence": "official",
            }
        )
    for e in db.scalars(select(Event)).all():
        event_id = f"event:{e.id}"
        nodes.append(
            {
                "id": event_id,
                "label": e.kind,
                "type": "Treasury Event",
                "date": e.announced_at,
            }
        )
        edges.append(
            {
                "id": f"event-edge:{e.id}",
                "source": f"company:{e.company_id}",
                "target": event_id,
                "type": "PURCHASED_BITCOIN"
                if e.kind == "Bitcoin Purchase"
                else "SOLD_BITCOIN",
                "evidence_url": e.evidence.url,
                "as_of": e.announced_at,
                "confidence": "official",
            }
        )
    return {"nodes": nodes, "edges": edges}


class ScenarioRequest(BaseModel):
    ticker: str = Field(min_length=1, max_length=32)
    price_usd: Decimal = Field(gt=0, le=100000000)
    additional_btc: Decimal = Field(default=Decimal(0), ge=0, le=10000000)
    additional_debt_usd: Decimal = Field(default=Decimal(0), ge=0, le=1000000000000)
    new_shares: Decimal = Field(default=Decimal(0), ge=0, le=1000000000000)
    assumed_mnav: Decimal = Field(default=Decimal(1), ge=0, le=100)
    cash_usd: Decimal | None = Field(default=None, ge=0)
    debt_usd: Decimal | None = Field(default=None, ge=0)
    shares: Decimal | None = Field(default=None, gt=0)


@app.post("/api/scenario")
def scenario(request: ScenarioRequest, db: Session = Depends(db_session)):
    company = db.scalar(select(Company).where(Company.ticker == request.ticker.upper()))
    if not company:
        raise HTTPException(404, "Company not found")
    holding, financial = (
        latest_holding(db, company.id),
        latest_financial(db, company.id),
    )
    if not holding:
        raise HTTPException(422, "No verified holdings snapshot")
    shares = request.shares or (financial.shares if financial else None)
    debt = (
        request.debt_usd
        if request.debt_usd is not None
        else (financial.debt if financial else None)
    )
    cash = (
        request.cash_usd
        if request.cash_usd is not None
        else (financial.cash if financial else None)
    )
    result = simulate(
        holding.btc,
        request.price_usd,
        holding.cost_usd,
        shares,
        debt,
        cash,
        request.additional_btc,
        request.additional_debt_usd,
        request.new_shares,
        request.assumed_mnav,
    )
    return {
        "ticker": company.ticker,
        "kind": "user_scenario",
        "assumptions": request.model_dump(mode="json"),
        "results": {key: num(value) for key, value in result.items()},
        "formulas": {
            "btc_asset_value": "(disclosed BTC + additional BTC) × scenario BTC price",
            "unrealized_pnl": "BTC value − (disclosed cost + additional BTC × scenario BTC price)",
            "treasury_nav": "BTC asset value + cash − debt",
            "market_cap": "treasury NAV × assumed mNAV",
            "stock_price": "estimated market cap ÷ (shares + new shares)",
        },
        "warning": "Illustrative assumptions only. No forecast of actual stock price or corporate behavior.",
    }


@app.get("/api/companies/{ticker}/report")
def report(
    ticker: str,
    format: Literal["json", "csv", "html", "pdf"] = "html",
    db: Session = Depends(db_session),
):
    data = company(ticker, db)
    if format == "json":
        return data
    if format == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["metric", "value"])
        for key, value in data.items():
            if isinstance(value, (str, int, float)) or value is None:
                writer.writerow([key, value if value is not None else "N/A"])
        return Response(
            output.getvalue(),
            media_type="text/csv",
            headers={
                "Content-Disposition": f'attachment; filename="{ticker.upper()}-treasury.csv"'
            },
        )
    body = f"<h1>{escape(data['name'])}</h1><p>Bitcoin Treasury Intelligence · Evidence-backed research brief</p>"
    for title, key in [
        ("Disclosed BTC", "btc_holdings"),
        ("BTC value USD", "btc_asset_value_usd"),
        ("Acquisition cost USD", "cost_usd"),
        ("Unrealized P&L USD", "unrealized_pnl_usd"),
        ("Equity mNAV", "equity_mnav"),
        ("BTC per share", "btc_per_share"),
    ]:
        body += f"<section><strong>{title}</strong><span>{escape(data[key] or 'N/A')}</span></section>"
    body += f"<h2>Evidence and limitations</h2><p>Holdings as of {escape(data['holdings_as_of'] or 'N/A')}. BTC spot price as of {escape(data['btc_price_as_of'] or 'N/A')}.</p>"
    body += f"<p>{escape(data['holdings_note'] or 'Portfolio-wide cost is not inferred from partial purchases.')}</p>"
    body += (
        f"<p>Primary source: <a href='{escape(data['source']['url'])}'>{escape(data['source']['title'])}</a></p>"
        if data["source"]
        else ""
    )
    if data["events"]:
        body += "<h2>Disclosed treasury events</h2>"
        for event in data["events"]:
            body += f"<section><span>{escape(event['announced_at'])} {escape(event['kind'])}</span><span>{escape(event['btc'] or 'N/A')} BTC</span></section>"
    body += "<p>Methodology: BTC value = BTC × spot price; mNAV = market capitalization ÷ BTC value. Missing inputs remain N/A. This is not investment advice.</p>"
    if format == "html":
        return HTMLResponse(
            f"<!doctype html><html lang='en'><meta charset='utf-8'><title>{escape(data['name'])} | BTI Report</title><style>body{{max-width:800px;margin:60px auto;background:#111820;color:#e6e8ea;font:16px Arial;padding:24px}}h1{{color:#f7931a}}section{{display:flex;justify-content:space-between;border-bottom:1px solid #39414b;padding:16px 0}}a{{color:#f7931a}}</style>{body}</html>"
        )
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setFillColor(colors.HexColor("#111820"))
    pdf.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
    pdf.setFillColor(colors.HexColor("#f7931a"))
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, 790, "BITCOIN TREASURY INTELLIGENCE")
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 17)
    pdf.drawString(50, 745, data["name"])
    y = 700
    for title, key in [
        ("Disclosed BTC", "btc_holdings"),
        ("BTC value USD", "btc_asset_value_usd"),
        ("Acquisition cost USD", "cost_usd"),
        ("Unrealized P&L USD", "unrealized_pnl_usd"),
        ("Equity mNAV", "equity_mnav"),
        ("BTC per share", "btc_per_share"),
    ]:
        pdf.setFont("Helvetica", 11)
        pdf.drawString(50, y, title)
        pdf.drawRightString(545, y, data[key] or "N/A")
        y -= 35
    pdf.setFont("Helvetica", 9)
    pdf.drawString(
        50,
        435,
        f"Holdings as of {data['holdings_as_of'] or 'N/A'} | BTC spot as of {data['btc_price_as_of'] or 'N/A'}",
    )
    pdf.drawString(
        50,
        410,
        "Primary source: " + (data["source"]["publisher"] if data["source"] else "N/A"),
    )
    if data["source"]:
        source_url = data["source"]["url"]
        pdf.setFillColor(colors.HexColor("#f7931a"))
        pdf.drawString(50, 380, source_url[:85])
        pdf.linkURL(source_url, (50, 376, 545, 392), relative=0)
        pdf.setFillColor(colors.white)
    if data["events"]:
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(50, 345, "Disclosed treasury events")
        pdf.setFont("Helvetica", 9)
        for index, event in enumerate(data["events"][:5]):
            pdf.drawString(
                50,
                325 - index * 18,
                f"{event['announced_at']} | {event['kind']} | {event['btc'] or 'N/A'} BTC",
            )
    pdf.drawString(
        50,
        395,
        "Missing inputs are N/A. Scenario results are assumptions, not forecasts.",
    )
    pdf.drawString(50, 70, "Open-source research | Not investment advice")
    pdf.save()
    return Response(
        buffer.getvalue(),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{ticker.upper()}-treasury.pdf"'
        },
    )
