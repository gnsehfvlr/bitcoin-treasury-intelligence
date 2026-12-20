from datetime import datetime, timezone
from sqlalchemy import (
    DateTime,
    ForeignKey,
    BigInteger,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .db import Base


def utcnow():
    return datetime.now(timezone.utc)


class Company(Base):
    __tablename__ = "companies"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    ticker: Mapped[str] = mapped_column(String(32), unique=True)
    exchange: Mapped[str | None] = mapped_column(String(80))
    country: Mapped[str] = mapped_column(String(80))
    industry: Mapped[str] = mapped_column(String(100))
    company_type: Mapped[str] = mapped_column(String(100))
    website: Mapped[str | None] = mapped_column(String(500))
    ir_url: Mapped[str | None] = mapped_column(String(500))
    regulator_id: Mapped[str | None] = mapped_column(String(50))
    holdings = relationship("Holding", back_populates="company")


class Evidence(Base):
    __tablename__ = "evidence"
    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String(1000), unique=True)
    publisher: Mapped[str] = mapped_column(String(120))
    title: Mapped[str] = mapped_column(String(300))
    source_type: Mapped[str] = mapped_column(String(50))
    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )


class Holding(Base):
    __tablename__ = "holdings"
    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), index=True)
    as_of: Mapped[str] = mapped_column(String(10))
    known_at: Mapped[str] = mapped_column(String(10))
    btc: Mapped[float] = mapped_column(Numeric(24, 8))
    cost_usd: Mapped[float | None] = mapped_column(Numeric(28, 2))
    evidence_id: Mapped[int] = mapped_column(ForeignKey("evidence.id"))
    confidence: Mapped[str] = mapped_column(String(40), default="official")
    note: Mapped[str | None] = mapped_column(Text)
    company = relationship("Company", back_populates="holdings")
    evidence = relationship("Evidence")
    __table_args__ = (UniqueConstraint("company_id", "as_of", "evidence_id"),)


class Financial(Base):
    __tablename__ = "financials"
    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), index=True)
    as_of: Mapped[str] = mapped_column(String(10))
    known_at: Mapped[str] = mapped_column(String(10))
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    shares: Mapped[float | None] = mapped_column(Numeric(24, 0))
    diluted_shares: Mapped[float | None] = mapped_column(Numeric(24, 0))
    cash: Mapped[float | None] = mapped_column(Numeric(28, 2))
    debt: Mapped[float | None] = mapped_column(Numeric(28, 2))
    evidence_id: Mapped[int] = mapped_column(ForeignKey("evidence.id"))
    evidence = relationship("Evidence")
    __table_args__ = (UniqueConstraint("company_id", "as_of", "evidence_id"),)


class Price(Base):
    __tablename__ = "prices"
    id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[str] = mapped_column(String(32), index=True)
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    price: Mapped[float] = mapped_column(Numeric(24, 8))
    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )
    source_url: Mapped[str] = mapped_column(String(500))


class Event(Base):
    __tablename__ = "events"
    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), index=True)
    kind: Mapped[str] = mapped_column(String(80))
    period_start: Mapped[str | None] = mapped_column(String(10))
    period_end: Mapped[str | None] = mapped_column(String(10))
    announced_at: Mapped[str] = mapped_column(String(10))
    btc: Mapped[float | None] = mapped_column(Numeric(24, 8))
    value_usd: Mapped[float | None] = mapped_column(Numeric(28, 2))
    resulting_btc: Mapped[float | None] = mapped_column(Numeric(24, 8))
    evidence_id: Mapped[int] = mapped_column(ForeignKey("evidence.id"))
    fingerprint: Mapped[str] = mapped_column(String(64), unique=True)
    note: Mapped[str | None] = mapped_column(Text)
    evidence = relationship("Evidence")


class Wallet(Base):
    __tablename__ = "wallets"
    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), index=True)
    address: Mapped[str] = mapped_column(String(100), unique=True)
    attribution: Mapped[str] = mapped_column(String(60))
    custodian: Mapped[str | None] = mapped_column(String(150))
    evidence_id: Mapped[int] = mapped_column(ForeignKey("evidence.id"))
    confirmed_sats: Mapped[int | None] = mapped_column(BigInteger)
    checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    evidence = relationship("Evidence")
