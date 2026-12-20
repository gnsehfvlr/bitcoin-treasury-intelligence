from decimal import Decimal

import pytest

from app.collectors import BTC_ADDRESS, bounded_get, parse_mara_q3_2026, sec_companyfacts


def test_parse_explicit_filing_sentence():
    raw = b"<p>As of September 30, 2026, we held approximately 34,012 bitcoin, including other holdings.</p>"
    assert parse_mara_q3_2026(raw) == Decimal("34012")


def test_reject_missing_or_ambiguous_filing_value():
    with pytest.raises(ValueError):
        parse_mara_q3_2026(b"<p>We mined 34,012 bitcoin.</p>")


@pytest.mark.asyncio
async def test_reject_untrusted_url():
    with pytest.raises(ValueError):
        await bounded_get("http://127.0.0.1/internal")
    with pytest.raises(ValueError):
        await bounded_get("https://evil.example/document")


def test_address_gate():
    assert BTC_ADDRESS.fullmatch("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa")
    assert not BTC_ADDRESS.fullmatch("not-an-address")


@pytest.mark.asyncio
async def test_sec_placeholder_contact_is_rejected_before_network_access():
    with pytest.raises(ValueError, match="contact email"):
        await sec_companyfacts("0001050446", "Operator test@example.com")
