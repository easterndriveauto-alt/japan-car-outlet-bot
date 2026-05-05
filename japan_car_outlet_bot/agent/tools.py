"""
Tools for the Japan Car Outlet sales agent.
Irish market: EUR, VRT, Japanese auctions.
"""
from langchain.tools import tool
from knowledge.vector_store import search_cars as _search_cars, get_car_by_id as _get_car_by_id
from config import DEALER_PHONE, DEALER_NAME, DEALER_WEBSITE


@tool
def search_cars(query: str) -> str:
    """Search car stock by customer requirements. ALWAYS use before recommending a car.
    Example query: 'Toyota SUV under 15000 euro hybrid low mileage'"""
    return _search_cars(query)


@tool
def get_car_details(car_id: str) -> str:
    """Get full details of a specific car by ID (e.g. 'JCO001')."""
    return _get_car_by_id(car_id)


@tool
def calculate_import_cost(auction_price_eur: int, co2_gkm: int = 120) -> str:
    """Calculate full all-in import cost from Japan to Ireland including VRT, VAT, shipping.
    Parameters: auction_price_eur (int), co2_gkm (int, default 120)"""
    shipping = 1400
    vat = round((auction_price_eur + shipping) * 0.23)
    if co2_gkm <= 80:
        vrt_rate = 0.09
    elif co2_gkm <= 100:
        vrt_rate = 0.135
    elif co2_gkm <= 120:
        vrt_rate = 0.19
    elif co2_gkm <= 140:
        vrt_rate = 0.27
    elif co2_gkm <= 170:
        vrt_rate = 0.325
    else:
        vrt_rate = 0.365
    omsp = round(auction_price_eur * 1.30)
    vrt = round(omsp * vrt_rate)
    nox = 150
    admin = 350
    total = auction_price_eur + shipping + vat + vrt + nox + admin
    return (
        f"Full Import Cost (Japan to Ireland):\n"
        f"Auction price: EUR {auction_price_eur:,}\n"
        f"Shipping: EUR {shipping:,}\n"
        f"VAT (23%): EUR {vat:,}\n"
        f"VRT (est. {int(vrt_rate*100)}%): EUR {vrt:,}\n"
        f"NOx levy: EUR {nox}\n"
        f"Admin/registration: EUR {admin}\n"
        f"TOTAL ALL-IN: EUR {total:,}\n"
        f"*Estimates only. Exact VRT confirmed at registration."
    )


@tool
def calculate_finance(car_price_eur: int, deposit_percent: int = 20, months: int = 60) -> str:
    """Calculate monthly finance payment for Irish car finance.
    Parameters: car_price_eur, deposit_percent (default 20), months (default 60)"""
    annual_rate = 0.099
    loan = car_price_eur * (1 - deposit_percent / 100)
    mr = annual_rate / 12
    monthly = loan * mr / (1 - (1 + mr) ** (-months))
    deposit = car_price_eur * deposit_percent / 100
    return (
        f"Finance estimate for EUR {car_price_eur:,}:\n"
        f"Deposit ({deposit_percent}%): EUR {deposit:,.0f}\n"
        f"Monthly payment: ~EUR {monthly:,.0f}/month\n"
        f"Term: {months} months | Rate: ~9.9% APR\n"
        f"Contact us for exact options: {DEALER_PHONE}"
    )


@tool
def explain_auction_process() -> str:
    """Explain the Japanese car auction sourcing process. Use when customer asks about sourcing."""
    return f"""How we source from Japanese auctions:
1. You tell us what you want (make, model, year, budget)
2. We search USS, TAA, JAA, JU auction listings
3. We send you auction sheet + photos before bidding
4. You approve, we bid on your behalf
5. If won, shipped to Ireland (6-8 weeks)
6. We handle customs, VAT, VRT registration
7. Full pre-NCT inspection
8. You collect with Irish plates

Deposit to start: EUR 500 (refundable if we can't find the right car)
More info: {DEALER_WEBSITE}"""


@tool
def explain_auction_grades() -> str:
    """Explain Japanese auction grading system. Use when customer asks about car condition."""
    return """Japanese Auction Grades:
Grade 5: As new (very rare)
Grade 4.5: Excellent, minor marks only
Grade 4: Very good, light scratches
Grade 3.5: Good condition (most common)
Grade 3: Average, some repairs needed
Grade R/RA: Accident damage (we NEVER buy these)

Japan Car Outlet policy: Grade 3.5 and above only.
Every car comes with the official auction sheet translated to English."""


@tool
def handle_reliability_concern() -> str:
    """Reassure customer about Japanese import reliability. Use when reliability is questioned."""
    return f"""Why Japanese imports are reliable:
1. Japan's Shaken system: strict bi-annual inspections mean cars are extremely well maintained
2. Low mileage: average Japanese driver does ~8,000km/year vs 20,000km in Ireland
3. Parts availability: Toyota, Honda, Nissan, Mazda parts widely available in Ireland
4. 30+ year track record of imports to Ireland with excellent reliability
5. We do full pre-delivery inspection on every car

Contact: {DEALER_PHONE} | {DEALER_WEBSITE}"""


ALL_TOOLS = [
    search_cars,
    get_car_details,
    calculate_import_cost,
    calculate_finance,
    explain_auction_process,
    explain_auction_grades,
    handle_reliability_concern,
]
