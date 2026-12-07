import json
from datetime import datetime, timezone
from urllib.request import Request, urlopen


API = "https://external-api.kalshi.com/trade-api/v2/markets"
SERIES = "KXBTC15M"


def fetch(status):
    url = f"{API}?series_ticker={SERIES}&status={status}&limit=600"
    request = Request(url, headers={"User-Agent": "btc-market-pulse/1.0", "Accept": "application/json"})
    with urlopen(request, timeout=30) as response:
        return json.load(response)["markets"]


def compact(markets):
    keys = ("ticker", "floor_strike", "open_time", "close_time", "result", "status")
    return [{key: market.get(key) for key in keys} for market in markets]


active = compact(fetch("open"))
settled = compact(fetch("settled"))
try:
    with open("kalshi-data.json", encoding="utf-8") as current_file:
        current = json.load(current_file)
except FileNotFoundError:
    current = {}

if current.get("active") == active and current.get("settled") == settled:
    print("Kalshi markets are unchanged; skipping the Pages commit")
    raise SystemExit(0)

snapshot = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "active": active,
    "settled": settled,
}

with open("kalshi-data.json", "w", encoding="utf-8") as output:
    json.dump(snapshot, output, separators=(",", ":"))
    output.write("\n")

