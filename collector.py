#!/usr/bin/env python3
"""Collect public financial headlines and market indicators.

Uses only the Python standard library and public endpoints. It writes:
- data/latest.json
- index.html (a static page that can be served by GitHub Pages)
"""

from __future__ import annotations

import html
import json
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FEEDS = [
    ("Federal Reserve", "https://www.federalreserve.gov/feeds/press_all.xml"),
    ("European Central Bank", "https://www.ecb.europa.eu/rss/press.html"),
    ("U.S. SEC", "https://www.sec.gov/news/pressreleases.rss"),
]
USER_AGENT = "financial-info-collector/1.0 (public RSS reader)"


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()


def fetch_json(url: str):
    return json.loads(fetch(url).decode("utf-8"))


def text(node, tag: str) -> str:
    child = node.find(tag)
    return (child.text or "").strip() if child is not None else ""


def collect_feed(source: str, url: str, limit: int = 8) -> list[dict]:
    root = ET.fromstring(fetch(url))
    items = []
    for item in root.findall(".//item")[:limit]:
        title, link = text(item, "title"), text(item, "link")
        if title and link:
            items.append({
                "source": source,
                "title": title,
                "url": link,
                "published": text(item, "pubDate") or text(item, "date"),
            })
    return items


def coinbase_price(product: str) -> float:
    data = fetch_json(f"https://api.exchange.coinbase.com/products/{product}/ticker")
    return float(data["price"])


def deribit_dvol(currency: str) -> float:
    end = int(time.time() * 1000)
    start = end - 3 * 60 * 60 * 1000
    url = (
        "https://www.deribit.com/api/v2/public/get_volatility_index_data"
        f"?currency={currency}&start_timestamp={start}&end_timestamp={end}&resolution=3600"
    )
    rows = fetch_json(url)["result"]["data"]
    if not rows:
        raise ValueError(f"No DVOL data for {currency}")
    return float(rows[-1][4])  # latest hourly close


def collect() -> dict:
    headlines, errors = [], []
    for source, url in FEEDS:
        try:
            headlines.extend(collect_feed(source, url))
        except Exception as exc:  # keep other sources when one feed is down
            errors.append(f"{source}: {exc}")

    indicators = {}
    for label, fn in [
        ("btc_usd", lambda: coinbase_price("BTC-USD")),
        ("eth_usd", lambda: coinbase_price("ETH-USD")),
        ("btc_dvol", lambda: deribit_dvol("BTC")),
        ("eth_dvol", lambda: deribit_dvol("ETH")),
    ]:
        try:
            indicators[label] = round(fn(), 4)
        except Exception as exc:
            errors.append(f"{label}: {exc}")

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "indicators": indicators,
        "headlines": headlines,
        "errors": errors,
        "notes": {
            "dvol": "DVOL measures implied volatility, not price direction.",
            "scope": "Standalone public collector; the original hosted site has additional server-side collection and analysis.",
        },
    }


def render_html(data: dict) -> str:
    ind = data["indicators"]
    cards = "".join(
        f'<article><span>{html.escape(label)}</span><strong>{value:,.2f}</strong></article>'
        for label, value in [
            ("BTC / USD", ind.get("btc_usd")),
            ("ETH / USD", ind.get("eth_usd")),
            ("BTC DVOL", ind.get("btc_dvol")),
            ("ETH DVOL", ind.get("eth_dvol")),
        ] if isinstance(value, (int, float))
    )
    headlines = "".join(
        '<li><a href="{url}">{title}</a><small>{source} · {published}</small></li>'.format(
            url=html.escape(item["url"], quote=True),
            title=html.escape(item["title"]),
            source=html.escape(item["source"]),
            published=html.escape(item["published"]),
        )
        for item in data["headlines"]
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Financial Information Collector</title><link rel="stylesheet" href="style.css"></head>
<body><main><p class="eyebrow">Automated collection</p><h1>Financial Information</h1>
<p class="sub">Public central-bank and regulator headlines, BTC/ETH prices, and DVOL. Last collected {html.escape(data['generated_at_utc'])}.</p>
<section class="grid">{cards}</section>
<p class="note">DVOL measures implied volatility, not price direction.</p>
<h2>Latest headlines</h2><ul>{headlines}</ul></main></body></html>
"""


def main() -> None:
    data = collect()
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "latest.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(data), encoding="utf-8")
    print(f"Collected {len(data['headlines'])} headlines; indicators={data['indicators']}; errors={data['errors']}")


if __name__ == "__main__":
    main()
