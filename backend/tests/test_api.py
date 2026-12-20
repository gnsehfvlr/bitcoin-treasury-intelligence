from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.main import app, db_session
from app.models import Company, Event, Holding, Price
from app.seed import seed


def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        seed(db)
        seed(db)
        assert db.query(Company).count() == 4
        assert db.query(Holding).count() == 18
        assert db.query(Event).count() == 4
        db.add(
            Price(
                symbol="BTC",
                currency="USD",
                price="50000",
                source_url="https://mempool.space/api/v1/prices",
            )
        )
        db.commit()

    def override():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[db_session] = override
    return TestClient(app)


def test_overview_and_source_provenance():
    with client() as c:
        result = c.get("/api/overview")
        assert result.status_code == 200
        data = result.json()
        assert data["tracked_companies"] == 4
        assert data["btc_price_stale"] is False
        assert data["btc_price_as_of"].endswith("Z")
        assert data["total_btc"] == "943021.00000000"
        assert Decimal(data["total_value_usd"]) == Decimal("47151050000")
        strategy = next(row for row in data["companies"] if row["ticker"] == "MSTR")
        assert Decimal(strategy["cost_usd"]) == Decimal("64347000000")
        assert (
            abs(Decimal(strategy["average_acquisition_price_usd"]) - Decimal("75392"))
            < 1
        )
        assert all(
            row["source"]["url"].startswith("https://") for row in data["companies"]
        )
        assert all(
            row["source"]["checked_at"].startswith("2026-12-20T18:39")
            and row["source"]["checked_at"].endswith("Z")
            for row in data["companies"]
        )
    app.dependency_overrides.clear()


def test_company_history_graph_and_reports():
    with client() as c:
        company = c.get("/api/companies/TSLA").json()
        assert company["btc_holdings"] == "11509.00000000"
        assert company["cost_usd"] == "386000000.00"
        assert Decimal(company["unrealized_pnl_usd"]) == Decimal("189450000")
        assert len(company["holdings_history"]) == 1
        graph = c.get("/api/graph").json()
        assert len(graph["nodes"]) == 11
        assert len(graph["edges"]) == 12
        assert all(edge["evidence_url"] for edge in graph["edges"])
        assert c.get("/api/companies/TSLA/report?format=pdf").content.startswith(
            b"%PDF"
        )
        assert "metric,value" in c.get("/api/companies/TSLA/report?format=csv").text
        assert "<html" in c.get("/api/companies/TSLA/report?format=html").text
    app.dependency_overrides.clear()


def test_scenario_and_validation():
    with client() as c:
        result = c.post(
            "/api/scenario",
            json={
                "ticker": "TSLA",
                "price_usd": "50000",
                "cash_usd": "20000000",
                "debt_usd": "10000000",
            },
        )
        assert result.status_code == 200
        assert Decimal(result.json()["results"]["estimated_treasury_nav"]) == Decimal(
            "585450000"
        )
        assert (
            c.post(
                "/api/scenario", json={"ticker": "TSLA", "price_usd": -1}
            ).status_code
            == 422
        )
        assert c.get("/api/companies/UNKNOWN").status_code == 404
    app.dependency_overrides.clear()
