# MAK Capital - Liquid ETF Dashboard (Weekly RSI x RS)

One liquid, long-listed NSE ETF per sector, classified on weekly RSI (5 zones) and harmonised with
flexible-lookback Relative Strength (21 / 55 / 123 weeks or any custom value) for contra investing.
Refreshes hourly in market hours (09:50-15:50 IST) and once at EOD (17:00 IST), Monday-Friday.

## Go live (about 5 minutes, no PC needed afterwards)
1. On GitHub create a new **public** repository named `mak-etf-dashboard`.
2. Upload every file and folder from this project (keep `.github/workflows/update-dashboard.yml`).
3. Repo **Settings > Pages > Build and deployment > Source: GitHub Actions**.
4. Repo **Actions** tab > "Update MAK Liquid ETF Dashboard" > **Run workflow**.
5. Your link: `https://<your-github-username>.github.io/mak-etf-dashboard/`

## Change things
* `config.py` - ETF candidates per sector, minimum listing years (3), minimum liquidity
  (median Rs 0.5 cr/day), RS look-backs. The builder keeps the single most liquid qualifying
  ETF per sector; sectors with none are listed under "Sectors without a qualifying ETF".
* A ticker that is not found on the data feed is skipped automatically. Check the Actions log
  of the first run (it prints every excluded sector) and fix symbols in `config.py` if needed.
* GitHub pauses scheduled workflows after 60 days without any repo activity - press
  "Run workflow" once in a while (or commit anything) to keep the schedule alive.

## Test the layout locally (synthetic data, never publish)
    pip install -r requirements.txt
    python build_dashboard.py --demo --out preview
