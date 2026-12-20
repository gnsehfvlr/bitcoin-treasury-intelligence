"""Source-specific, read-only collectors. No user-supplied fetch URLs are accepted."""

import asyncio
import re
from datetime import datetime, timezone
from decimal import Decimal
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Company, Evidence, Holding, Wallet

MAX_BYTES = 5_000_000
ALLOWED_HOSTS = {"data.sec.gov", "ir.mara.com", "mempool.space", "blockstream.info"}
MARA_FILING = "https://ir.mara.com/sec-filings/all-sec-filings/content/0001507605-26-000028/mara-20260930.htm"


async def bounded_get(
    url: str,
    user_agent: str = "BitcoinTreasuryIntelligence/0.1 (https://github.com/gnsehfvlr/bitcoin-treasury-intelligence)",
) -> bytes:
    parsed = urlparse(url)
    if (
        parsed.scheme != "https"
        or parsed.hostname not in ALLOWED_HOSTS
        or parsed.username
        or parsed.password
    ):
        raise ValueError("Source URL is not allowlisted")
    for attempt in range(3):
        try:
            async with httpx.AsyncClient(
                timeout=15, follow_redirects=False, headers={"User-Agent": user_agent}
            ) as client:
                async with client.stream("GET", url) as response:
                    if response.status_code in (429, 500, 502, 503, 504):
                        raise httpx.HTTPStatusError(
                            "Retryable source response",
                            request=response.request,
                            response=response,
                        )
                    response.raise_for_status()
                    chunks = []
                    size = 0
                    async for chunk in response.aiter_bytes():
                        size += len(chunk)
                        if size > MAX_BYTES:
                            raise ValueError("Source document exceeds size limit")
                        chunks.append(chunk)
                    return b"".join(chunks)
        except (httpx.TimeoutException, httpx.NetworkError, httpx.HTTPStatusError):
            if attempt == 2:
                raise
            await asyncio.sleep(2**attempt)
    raise RuntimeError("Unreachable")


async def sec_companyfacts(cik: str, user_agent: str):
    """Standard XBRL facts only; custom BTC taxonomy is absent from Company Facts."""
    if not re.fullmatch(r"\d{10}", cik):
        raise ValueError("CIK must contain ten digits")
    if not user_agent or "@" not in user_agent or "example.com" in user_agent.lower():
        raise ValueError("SEC_USER_AGENT must identify a contact email")
    raw = await bounded_get(
        f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json", user_agent
    )
    payload = httpx.Response(200, content=raw).json()
    if str(payload.get("cik", "")).zfill(10) != cik or "facts" not in payload:
        raise ValueError("SEC response CIK or facts mismatch")
    return payload


def parse_mara_q3_2026(raw: bytes) -> Decimal:
    if len(raw) > MAX_BYTES:
        raise ValueError("Filing exceeds size limit")
    text = BeautifulSoup(raw, "html.parser").get_text(" ", strip=True)
    match = re.search(
        r"As of September\s+30,\s+2026,\s+we held approximately\s+([\d,]+)\s+bitcoin",
        text,
        re.IGNORECASE,
    )
    if not match:
        raise ValueError("Expected explicit MARA holdings sentence was not found")
    result = Decimal(match.group(1).replace(",", ""))
    if result <= 0 or result > 21_000_000:
        raise ValueError("Holdings outside feasible range")
    return result


async def verify_mara_filing(db: Session):
    """Recheck the primary filing; preserve any disagreement for human review."""
    raw = await bounded_get(MARA_FILING)
    observed = parse_mara_q3_2026(raw)
    company = db.scalar(select(Company).where(Company.ticker == "MARA"))
    evidence = db.scalar(select(Evidence).where(Evidence.url == MARA_FILING))
    stored = db.scalar(
        select(Holding).where(
            Holding.company_id == company.id,
            Holding.as_of == "2026-09-30",
            Holding.evidence_id == evidence.id,
        )
    )
    verified_at = datetime.now(timezone.utc)
    if stored and observed == stored.btc:
        evidence.checked_at = verified_at
        db.commit()
    return {
        "observed_btc": str(observed),
        "stored_btc": str(stored.btc) if stored else None,
        "matches": bool(stored and observed == stored.btc),
        "source_url": MARA_FILING,
        "verified_at": verified_at.isoformat(),
    }


BTC_ADDRESS = re.compile(
    r"^(bc1[ac-hj-np-z02-9]{11,71}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})$"
)


async def mainnet_utxos(address: str):
    if not BTC_ADDRESS.fullmatch(address):
        raise ValueError("Invalid mainnet address format")
    url = f"https://mempool.space/api/address/{address}/utxo"
    raw = await bounded_get(url)
    payload = httpx.Response(200, content=raw).json()
    if not isinstance(payload, list):
        raise ValueError("UTXO response must be an array")
    total = 0
    for item in payload:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("value"), int)
            or item["value"] < 0
            or "txid" not in item
            or "status" not in item
        ):
            raise ValueError("Invalid UTXO record")
        if item["status"].get("confirmed"):
            total += item["value"]
    return {
        "address": address,
        "confirmed_sats": total,
        "confirmed_btc": str(Decimal(total) / Decimal(100_000_000)),
        "source_url": url,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


async def refresh_attributed_wallets(db: Session):
    results = []
    for wallet in db.scalars(select(Wallet)).all():
        if wallet.attribution not in (
            "Officially Confirmed",
            "Independently Corroborated",
        ):
            continue
        result = await mainnet_utxos(wallet.address)
        wallet.confirmed_sats = result["confirmed_sats"]
        wallet.checked_at = datetime.now(timezone.utc)
        results.append(result)
    db.commit()
    return results
