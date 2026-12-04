#!/usr/bin/env python3
"""
MAK Capital - Liquid ETF Dashboard builder
------------------------------------------
1. Downloads daily history for every candidate ETF + the Nifty benchmarks
2. Picks ONE liquid, long-listed ETF per sector (rules in config.py)
3. Converts to weekly bars (the current, still-forming week is included)
4. Writes a single self-contained index.html (logo, branding, data and charts inside)

Usage:
    python build_dashboard.py --out site            # live data
    python build_dashboard.py --demo --out preview  # synthetic data, layout test only
"""
import argparse
import datetime as dt
import base64
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import config as C

HERE = Path(__file__).resolve().parent
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


# ------------------------------------------------------------------ data access
def _clean(df):
    df = df[["Close", "Volume"]].copy()
    df.index = pd.to_datetime(df.index)
    if getattr(df.index, "tz", None) is not None:
        df.index = df.index.tz_localize(None)
    df.index = df.index.normalize()
    df = df[~df.index.duplicated(keep="last")].dropna(subset=["Close"])
    df = df[df["Close"] > 0]
    return df.sort_index()


def fetch_live(symbols):
    import yfinance as yf

    out = {}
    chunk = 15
    for i in range(0, len(symbols), chunk):
        part = symbols[i:i + chunk]
        try:
            raw = yf.download(part, period="max", interval="1d", auto_adjust=False,
                              group_by="ticker", progress=False, threads=True)
        except Exception as exc:  # noqa: BLE001
            print(f"  batch failed ({exc}); falling back to single downloads")
            raw = None
        for s in part:
            df = None
            try:
                if raw is not None and isinstance(raw.columns, pd.MultiIndex) and s in raw.columns.get_level_values(0):
                    df = raw[s]
                elif raw is not None and not isinstance(raw.columns, pd.MultiIndex) and len(part) == 1:
                    df = raw
                if df is None or df.dropna(subset=["Close"]).empty:
                    df = yf.Ticker(s).history(period="max", auto_adjust=False)
                if df is not None and not df.empty:
                    out[s] = _clean(df)
            except Exception as exc:  # noqa: BLE001
                print(f"  {s}: no data ({exc})")
    return out


def fetch_demo(symbols):
    """Synthetic random walks - ONLY to test the layout. Never published."""
    rng = np.random.default_rng(7)
    out = {}
    end = pd.Timestamp.today().normalize()
    for k, s in enumerate(symbols):
        years = 1.2 if k % 9 == 4 else 14
        idx = pd.bdate_range(end - pd.Timedelta(days=int(365 * years)), end)
        drift = rng.normal(0.0004, 0.0004)
        vol = rng.uniform(0.008, 0.016)
        # slow cycle so RSI visits different zones
        cyc = 0.0016 * np.sin(np.arange(len(idx)) / rng.uniform(70, 160) + rng.uniform(0, 6))
        ret = drift + cyc + rng.normal(0, vol, len(idx))
        close = 100 * np.exp(np.cumsum(ret))
        vol_units = rng.uniform(2e5, 3e6) * np.ones(len(idx))
        out[s] = pd.DataFrame({"Close": close, "Volume": vol_units}, index=idx)
    return out


# ------------------------------------------------------------------ selection
def stats(df):
    first, last = df.index[0], df.index[-1]
    years = (last - first).days / 365.25
    tail = df.tail(C.LIQ_WINDOW)
    tv = (tail["Close"] * tail["Volume"]).fillna(0).values
    turnover = float(np.median(tv) / 1e7) if len(tv) else 0.0  # Rs crore
    return {"first": first, "last": last, "years": years, "turnover": turnover, "bars": len(df)}


def classify(st):
    if st["years"] >= C.MIN_YEARS_CORE and st["turnover"] >= C.MIN_TURNOVER_CR:
        return "core"
    if st["years"] >= C.MIN_YEARS_EMERGING and st["turnover"] >= C.MIN_TURNOVER_CR:
        return "emerging"
    return None


def pick(universe, data):
    chosen, excluded = [], []
    for row in universe:
        tried = []
        best = None
        for sym, name in row["candidates"]:
            df = data.get(sym + ".NS")
            if df is None or len(df) < 30:
                tried.append({"ticker": sym, "note": "no data"})
                continue
            st = stats(df)
            tier = classify(st)
            tried.append({"ticker": sym, "years": round(st["years"], 1), "turnover_cr": round(st["turnover"], 2),
                          "note": tier or "fails rules"})
            rank = (0 if tier == "core" else 1 if tier == "emerging" else 2, -st["turnover"])
            if best is None or rank < best[0]:
                best = (rank, sym, name, st, tier)
                print("  ", row["sector"], "->", tried)
        if best is not None and best[4] is not None:
            _, sym, name, st, tier = best
            chosen.append({"row": row, "ticker": sym, "name": name, "st": st, "tier": tier})
        else:
            if best is None:
                reason = "Ticker(s) not found on the data feed - check the symbol in config.py"
            else:
                _, sym, name, st, _t = best
                bits = []
                if st["years"] < C.MIN_YEARS_EMERGING:
                    bits.append(f"listed only {st['years']:.1f} yrs")
                if st["turnover"] < C.MIN_TURNOVER_CR:
                    bits.append(f"median turnover Rs {st['turnover']:.2f} cr/day")
                reason = f"Best candidate {sym}: " + ", ".join(bits)
            excluded.append({"sector": row["sector"], "group": row["group"], "reason": reason, "tried": tried})
    return chosen, excluded


# ------------------------------------------------------------------ weekly conversion
def to_weekly(df):
    w = df["Close"].resample("W-FRI").last().dropna()
    return w


def build_payload(data, demo):
    symbols_bench = {k: v["symbol"] for k, v in C.BENCHMARKS.items()}
    bw = {}
    for key, sym in symbols_bench.items():
        if sym in data and len(data[sym]) > 200:
            bw[key] = to_weekly(data[sym])
    if not bw:
        sys.exit("ERROR: no benchmark data could be downloaded - aborting so the last good page stays live")
    default_bench = C.DEFAULT_BENCH if C.DEFAULT_BENCH in bw else next(iter(bw))

    chosen, excluded = pick(C.UNIVERSE, data)
    if len(chosen) < 6 and not demo:
        sys.exit(f"ERROR: only {len(chosen)} ETFs resolved - aborting so the last good page stays live")

    all_weeks = None
    for s in bw.values():
        all_weeks = s.index if all_weeks is None else all_weeks.union(s.index)
    for c in chosen:
        wk = to_weekly(data[c["ticker"] + ".NS"])
        c["weekly"] = wk
        all_weeks = all_weeks.union(wk.index)
    all_weeks = all_weeks.sort_values()[-C.WEEKS_KEPT:]

    def arr(series):
        s = series.reindex(all_weeks).ffill(limit=1)
        return [None if pd.isna(v) else round(float(v), 4) for v in s.values]

    last_session = max(data[c["ticker"] + ".NS"].index[-1] for c in chosen)
    now_ist = dt.datetime.now(IST)

    etfs = []
    for c in chosen:
        df = data[c["ticker"] + ".NS"]
        etfs.append({
            "id": c["ticker"],
            "ticker": c["ticker"],
            "name": c["name"],
            "sector": c["row"]["sector"],
            "short": c["row"].get("short", c["row"]["sector"]),
            "group": c["row"]["group"],
            "tier": c["tier"],
            "listed": c["st"]["first"].strftime("%Y-%m-%d"),
            "years": round(c["st"]["years"], 1),
            "turnover_cr": round(c["st"]["turnover"], 2),
            "last_date": df.index[-1].strftime("%Y-%m-%d"),
            "close": arr(c["weekly"]),
        })

    return {
        "demo": demo,
        "generated_ist": now_ist.strftime("%d %b %Y, %I:%M %p IST"),
        "generated_iso": now_ist.isoformat(),
        "last_session": last_session.strftime("%Y-%m-%d"),
        "weeks": [d.strftime("%Y-%m-%d") for d in all_weeks],
        "bench": {k: {"name": C.BENCHMARKS[k]["name"], "close": arr(v)} for k, v in bw.items()},
        "default_bench": default_bench,
        "rs_lookbacks": C.RS_LOOKBACKS,
        "default_rs": C.DEFAULT_RS,
        "rsi_len": C.RSI_LEN,
        "watch": {"rsi_max": C.WATCH_RSI_MAX, "max_gain_4w": C.WATCH_MAX_GAIN_4W, "max_rows": C.WATCH_MAX_ROWS, "bottom_rsi": C.WATCH_BOTTOM_RSI, "bottom_weeks": C.WATCH_BOTTOM_WEEKS},
        "rules": {"min_years": C.MIN_YEARS_CORE, "min_emerging": C.MIN_YEARS_EMERGING,
                  "min_turnover_cr": C.MIN_TURNOVER_CR, "liq_window": C.LIQ_WINDOW},
        "etfs": etfs,
        "excluded": excluded,
    }


def b64(path):
    p = HERE / path
    if not p.exists():
        p = HERE / Path(path).name
    return base64.b64encode(p.read_bytes()).decode()

def render(payload, out_dir):
    tpl = (HERE / "template.html").read_text(encoding="utf-8")
    blob = json.dumps(payload, separators=(",", ":"), allow_nan=False).replace("</", "<\\/")
    html = (tpl.replace("__DATA_JSON__", blob)
               .replace("__LOGO_HEADER__", "data:image/png;base64," + b64("assets/mak_logo_header.png"))
               .replace("__LOGO_FULL__", "data:image/png;base64," + b64("assets/mak_logo_full.png")))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(html, encoding="utf-8")
    (out / ".nojekyll").write_text("")
    return out / "index.html"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="site")
    ap.add_argument("--demo", action="store_true", help="synthetic data for layout testing only")
    args = ap.parse_args()

    symbols = [c[0] + ".NS" for row in C.UNIVERSE for c in row["candidates"]]
    symbols += [b["symbol"] for b in C.BENCHMARKS.values()]
    symbols = list(dict.fromkeys(symbols))
    print(f"Fetching {len(symbols)} symbols ({'DEMO' if args.demo else 'live'}) ...")
    data = fetch_demo(symbols) if args.demo else fetch_live(symbols)
    payload = build_payload(data, args.demo)
    path = render(payload, args.out)
    core = sum(1 for e in payload["etfs"] if e["tier"] == "core")
    print(f"OK  {len(payload['etfs'])} ETFs ({core} core) | {len(payload['excluded'])} sectors excluded -> {path}")
    for e in payload["excluded"]:
        print("   excluded:", e["sector"], "-", e["reason"])


if __name__ == "__main__":
    main()
