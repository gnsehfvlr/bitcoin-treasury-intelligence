import os

import httpx
import pytest

from app.collectors import (
    bounded_get,
    mainnet_utxos,
    parse_mara_q3_2026,
    sec_companyfacts,
)


@pytest.mark.live
@pytest.mark.asyncio
async def test_live_mara_primary_filing():
    raw = await bounded_get(
        "https://ir.mara.com/sec-filings/all-sec-filings/content/0001507605-26-000028/mara-20260930.htm"
    )
    assert parse_mara_q3_2026(raw) == 34012


@pytest.mark.live
@pytest.mark.asyncio
async def test_live_btc_price():
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get("https://mempool.space/api/v1/prices")
        response.raise_for_status()
        assert response.json()["USD"] > 0


@pytest.mark.live
@pytest.mark.asyncio
async def test_live_mainnet_utxo_cross_explorer():
    # Public mining payout address used only to validate the adapter, not a company attribution.
    address = "bc1qtm7ye0wm085hhv88japwkalmwkt3amec5z9c7a3unv05tfg6y2pstr3xfz"
    mempool = await mainnet_utxos(address)
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(
            f"https://blockstream.info/api/address/{address}/utxo"
        )
        response.raise_for_status()
    independent_sum = sum(
        item["value"] for item in response.json() if item["status"].get("confirmed")
    )
    assert mempool["confirmed_sats"] == independent_sum


@pytest.mark.live
@pytest.mark.asyncio
async def test_live_sec_companyfacts():
    agent = os.getenv("SEC_USER_AGENT")
    if not agent:
        pytest.skip("SEC_USER_AGENT with real contact email is required")
    data = await sec_companyfacts("0001050446", agent)
    assert data["cik"] == 1050446
