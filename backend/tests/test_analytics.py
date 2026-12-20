from decimal import Decimal

from app.analytics import (
    acquisition_price,
    asset_value,
    btc_yield,
    enterprise_value,
    ratio,
    simulate,
    split_adjusted,
    unrealized_pnl,
)


def test_asset_value_exact_decimal():
    assert asset_value("1.125", "40000.01") == Decimal("45000.01125")


def test_average_cost_requires_full_inputs():
    assert acquisition_price("386000000", "11509") == Decimal("386000000") / Decimal(
        "11509"
    )
    assert acquisition_price(None, "11509") is None
    assert acquisition_price("100", "0") is None


def test_unrealized_pnl_positive_negative_and_missing():
    assert unrealized_pnl("500", "400") == Decimal("100")
    assert unrealized_pnl("300", "400") == Decimal("-100")
    assert unrealized_pnl("300", None) is None


def test_mnav_denominator_guard():
    assert ratio("200", "100") == Decimal(2)
    assert ratio("200", "0") is None
    assert ratio(None, "100") is None


def test_enterprise_value_requires_all_inputs():
    assert enterprise_value("1000", "200", "100", "50") == Decimal("1150")
    assert enterprise_value("1000", None, "100") is None


def test_btc_per_share_and_sats():
    per_share = ratio("1000", "2000000")
    assert per_share == Decimal("0.0005")
    assert per_share * Decimal("100000000") == Decimal("50000")


def test_btc_yield_uses_historical_denominators():
    assert btc_yield("200", "200", "100", "100") == Decimal(0)
    assert btc_yield("200", "100", "100", "100") == Decimal(1)
    assert btc_yield("200", "100", "100", None) is None


def test_stock_split_and_dilution():
    assert split_adjusted("100", "4") == Decimal("400")
    assert split_adjusted("100", "0") is None
    assert ratio("100", "200") < ratio("100", "100")


def test_scenario_hand_calculation():
    result = simulate(
        "10", "50000", "400000", "1000", "100000", "20000", "2", "10000", "100", "1.5"
    )
    assert result["btc_asset_value"] == Decimal("600000")
    assert result["unrealized_pnl"] == Decimal("100000")
    assert result["debt_to_btc_value"] == Decimal("110000") / Decimal("600000")
    assert result["estimated_treasury_nav"] == Decimal("510000")
    assert result["estimated_market_cap"] == Decimal("765000.0")
    assert result["scenario_stock_price"] == Decimal("765000") / Decimal("1100")


def test_scenario_missing_financials_stays_missing():
    result = simulate("10", "50000")
    assert result["btc_asset_value"] == Decimal("500000")
    assert result["estimated_treasury_nav"] is None
    assert result["scenario_stock_price"] is None
