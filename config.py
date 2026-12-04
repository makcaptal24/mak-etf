"""
MAK Capital - Liquid ETF Dashboard : configuration
Edit this file to change the ETF universe, liquidity rules or RS look-backs.
Symbols are NSE tickers (the builder adds the ".NS" suffix).
"""

# ---- Qualification rules (one ETF per sector is picked automatically) -------------
MIN_YEARS_CORE = 3.0        # "long listing history": core table needs >= 3 years of trading
MIN_YEARS_EMERGING = 0.75   # sectors with no 3-year ETF show in a separate "emerging" table
MIN_TURNOVER_CR = 0.5       # median daily traded value (Rs crore, NSE) over the last LIQ_WINDOW sessions
LIQ_WINDOW = 60

# ---- Indicator settings ------------------------------------------------------------
WEEKS_KEPT = 420            # weekly bars shipped to the page (about 8 years)
RSI_LEN = 14                # weekly RSI length (Wilder)
RS_LOOKBACKS = [21, 55, 123]  # weekly RS look-backs offered in the page (custom value also allowed)
DEFAULT_RS = 21

# ---- Buying watchlist (top card): RSI and RS both rising, not already extended --------
WATCH_RSI_MAX = 55          # RSI must still be below this (not yet in positive-momentum / overbought territory)
WATCH_MAX_GAIN_4W = 10.0    # and the ETF must not have already run up more than this % in 4 weeks
WATCH_BOTTOM_RSI = 45       # must have touched the Oversold zone (RSI at or below this) at some point ...
WATCH_BOTTOM_WEEKS = 26     # ... within the last this-many weeks (the bottom it is now rising from)
WATCH_MAX_ROWS = 8          # list is sorted from the bottom (lowest RSI first)

BENCHMARKS = {
    "N500": {"name": "Nifty 500", "symbol": "^CRSLDX"},
    "N50": {"name": "Nifty 50", "symbol": "^NSEI"},
}
DEFAULT_BENCH = "N500"

# ---- Universe : one row per sector, candidates in order of preference --------------
# The builder measures every candidate and keeps the single most liquid one that
# satisfies the rules above. Unknown / delisted tickers are skipped automatically.
UNIVERSE = [
    # ---- Broad market
    {"sector": "Large Cap (Nifty 50)", "short": "Nifty 50", "group": "Broad Market", "candidates": [
        ("NIFTYBEES", "Nippon India ETF Nifty 50 BeES"),
        ("SETFNIF50", "SBI Nifty 50 ETF"),
        ("NIFTYIETF", "ICICI Pru Nifty 50 ETF")]},
    {"sector": "Next 50", "group": "Broad Market", "candidates": [
        ("JUNIORBEES", "Nippon India ETF Nifty Next 50 Junior BeES"),
        ("NEXT50IETF", "ICICI Pru Nifty Next 50 ETF")]},
    {"sector": "Midcap 150", "short": "Midcap", "group": "Broad Market", "candidates": [
                ("MID150BEES", "Nippon India ETF Nifty Midcap 150"),
        ("MIDCAPETF", "Mirae Asset Nifty Midcap 150 ETF"),
        ("MOM100", "Motilal Oswal Nifty Midcap 100 ETF")]},
    {"sector": "Smallcap 250", "short": "Smallcap", "group": "Broad Market", "candidates": [
        ("HDFCSML250", "HDFC Nifty Smallcap 250 ETF"),
        ("SMALL250", "Mirae Asset Nifty Smallcap 250 ETF"),
        ("GROWWSC250", "Groww Nifty Smallcap 250 ETF")]},

    # ---- Banking & finance
    {"sector": "Banks", "group": "Banking & Finance", "candidates": [
        ("BANKBEES", "Nippon India ETF Nifty Bank BeES"),
        ("BANKIETF", "ICICI Pru Nifty Bank ETF"),
        ("BANKBETA", "UTI Nifty Bank ETF")]},
    {"sector": "PSU Banks", "group": "Banking & Finance", "candidates": [
        ("PSUBNKBEES", "Nippon India ETF Nifty PSU Bank BeES")]},
    {"sector": "Private Banks", "short": "Pvt Banks", "group": "Banking & Finance", "candidates": [
        ("PVTBANIETF", "ICICI Pru Nifty Private Bank ETF"),
        ("SBIETFPB", "SBI Nifty Private Bank ETF")]},
    {"sector": "Financial Services", "short": "Fin Services", "group": "Banking & Finance", "candidates": [
        ("BFSI", "Mirae Asset Nifty Financial Services ETF"),
        ("FINIETF", "ICICI Pru Nifty Financial Services Ex-Bank ETF")]},

    # ---- Sectors
    {"sector": "IT", "group": "Sectors", "candidates": [
        ("ITBEES", "Nippon India ETF Nifty IT BeES"),
        ("ITIETF", "ICICI Pru Nifty IT ETF"),
        ("SBIETFIT", "SBI Nifty IT ETF"),
        ("ITETF", "Mirae Asset Nifty IT ETF")]},
    {"sector": "Pharma & Healthcare", "short": "Pharma", "group": "Sectors", "candidates": [
        ("PHARMABEES", "Nippon India ETF Nifty Pharma"),
        ("HEALTHIETF", "ICICI Pru Nifty Healthcare ETF")]},
    {"sector": "FMCG", "group": "Sectors", "candidates": [
        ("FMCGIETF", "Nifty FMCG ETF")]},
    {"sector": "Consumption", "group": "Sectors", "candidates": [
        ("CONSUMBEES", "Nippon India ETF Nifty India Consumption")]},
    {"sector": "Auto", "group": "Sectors", "candidates": [
        ("AUTOBEES", "Nippon India ETF Nifty Auto"),
        ("AUTOIETF", "ICICI Pru Nifty Auto ETF")]},
    {"sector": "Infrastructure", "group": "Sectors", "candidates": [
        ("INFRABEES", "Nippon India ETF Nifty Infra BeES")]},
    {"sector": "PSU / CPSE", "group": "Sectors", "candidates": [
        ("CPSEETF", "CPSE ETF")]},
    {"sector": "Metals", "group": "Sectors", "candidates": [
        ("METALIETF", "ICICI Pru Nifty Metal ETF"),
        ("METAL", "Nifty Metal ETF (METAL)")]},
    {"sector": "Energy / Oil & Gas", "short": "Oil & Gas", "group": "Sectors", "candidates": [
        ("OILIETF", "ICICI Pru Nifty Oil & Gas ETF")]},
    {"sector": "Realty", "group": "Sectors", "candidates": [
        ("MOREALTY", "Motilal Oswal Nifty Realty ETF")]},
    {"sector": "Defence", "group": "Sectors", "candidates": [
        ("MODEFENCE", "Motilal Oswal Nifty India Defence ETF")]},
    {"sector": "Manufacturing", "group": "Sectors", "candidates": [
        ("MAKEINDIA", "Mirae Asset Nifty India Manufacturing ETF")]},

    # ---- Asset classes & global
    {"sector": "Gold", "group": "Asset Class & Global", "candidates": [
        ("GOLDBEES", "Nippon India ETF Gold BeES"),
        ("GOLDIETF", "ICICI Pru Gold ETF"),
        ("SETFGOLD", "SBI Gold ETF")]},
    {"sector": "Silver", "group": "Asset Class & Global", "candidates": [
        ("SILVERBEES", "Nippon India Silver ETF"),
        ("SILVERIETF", "ICICI Pru Silver ETF")]},
    {"sector": "US Tech (Nasdaq 100)", "short": "Nasdaq 100", "group": "Asset Class & Global", "candidates": [
        ("MON100", "Motilal Oswal Nasdaq 100 ETF")]},
    {"sector": "Hong Kong (Hang Seng)", "short": "Hang Seng", "group": "Asset Class & Global", "candidates": [
        ("HNGSNGBEES", "Nippon India ETF Hang Seng BeES")]},
]
