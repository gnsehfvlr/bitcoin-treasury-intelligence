from decimal import Decimal, InvalidOperation

SATOSHIS = Decimal("100000000")
SUPPLY = Decimal("21000000")


def D(value):
    if value is None:
        return None
    try:
        return Decimal(str(value))
    except InvalidOperation:
        return None


def ratio(numerator, denominator):
    a, b = D(numerator), D(denominator)
    return a / b if a is not None and b is not None and b != 0 else None


def asset_value(btc, price):
    a, b = D(btc), D(price)
    return a * b if a is not None and b is not None else None


def acquisition_price(cost, btc):
    return ratio(cost, btc)


def unrealized_pnl(value, cost):
    a, b = D(value), D(cost)
    return a - b if a is not None and b is not None else None


def enterprise_value(market_cap, debt, cash, preferred=0):
    values = [D(x) for x in (market_cap, debt, cash, preferred)]
    return (
        values[0] + values[1] - values[2] + values[3]
        if all(x is not None for x in values)
        else None
    )


def btc_yield(current_btc, current_shares, prior_btc, prior_shares):
    current = ratio(current_btc, current_shares)
    prior = ratio(prior_btc, prior_shares)
    return (
        current / prior - 1 if current is not None and prior not in (None, 0) else None
    )


def split_adjusted(shares, factor):
    a, b = D(shares), D(factor)
    return a * b if a is not None and b is not None and b > 0 else None


def simulate(
    btc,
    price,
    cost=None,
    shares=None,
    debt=None,
    cash=None,
    additional_btc=0,
    additional_debt=0,
    new_shares=0,
    multiple=1,
):
    added_btc = D(additional_btc)
    b = D(btc) + added_btc
    p = D(price)
    s = D(shares) + D(new_shares) if shares is not None else None
    d = D(debt) + D(additional_debt) if debt is not None else None
    c = D(cash)
    value = b * p
    scenario_cost = D(cost) + added_btc * p if cost is not None else None
    nav = value + c - d if c is not None and d is not None else None
    market_cap = nav * D(multiple) if nav is not None else None
    return {
        "btc_asset_value": value,
        "unrealized_pnl": unrealized_pnl(value, scenario_cost),
        "btc_value_per_share": ratio(value, s),
        "debt_to_btc_value": ratio(d, value),
        "estimated_treasury_nav": nav,
        "estimated_market_cap": market_cap,
        "scenario_stock_price": ratio(market_cap, s),
    }
