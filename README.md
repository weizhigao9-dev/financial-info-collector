# Financial Information Collector

An automated collection site for US stock market information — news, futures, institutional positions, policy risks and macro data — refreshed every 10 minutes.

## Features
- Collects market news, prices and analysis every 10 minutes
- Every item is sourced and timestamped
- Coverage: debt markets, options, fund flows, CDS pricing, policy and macro risks
- Plain-language first: each briefing entry leads with what the indicator means before the numbers
- 14-day calendar to browse past issues or follow the latest

## Data sources
- Deribit (BTC/ETH DVOL, fetched server-side with fetch timestamps)
- Public market news and data feeds

## Tech
Python · JavaScript · REST APIs · scheduled collection every 10 minutes

## Notes
Built and maintained by Weizhi Gao, a second-year AI undergraduate. CDS figures are market-implied insurance prices, not realized defaults.
