# Financial Information Collector

A standalone, GitHub-ready version of my automated financial-information collection site.

## What it collects

- Federal Reserve, European Central Bank, and U.S. SEC public headlines
- BTC-USD and ETH-USD spot prices from Coinbase Exchange
- BTC and ETH DVOL from Deribit (implied volatility, not price direction)
- A timestamped JSON snapshot at `data/latest.json`
- A static `index.html` page generated from the latest snapshot

## Automation

`.github/workflows/collect.yml` runs the collector every hour and commits a new snapshot when the data changes. GitHub may delay scheduled workflows.

## Run locally

```bash
python3 collector.py
```

No API key or third-party Python package is required.

## Scope

This repository is the portable public version. My original hosted site collects additional debt, options, capital-flow, news, CDS, and analysis content on a server; that private/server component is not reproduced here.

## Tech

Python standard library, GitHub Actions, HTML, and CSS.
