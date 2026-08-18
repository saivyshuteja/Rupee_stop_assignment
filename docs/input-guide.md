# Portfolio input guide

## Fastest option - use the CSV template

Upload [portfolio_upload_template.csv](../data/sample/portfolio_upload_template.csv) from the dashboard's **Upload CSV** tab. Replace its sample rows with your own holdings and keep the header row unchanged.

| CSV column | Required | What to enter | Example |
|---|---:|---|---|
| `scheme_name` | Yes | Exact mutual-fund scheme name | `HDFC Flexi Cap Fund` |
| `category` | Yes | Scheme category; this drives allocation and risk classification | `Equity - Flexi Cap` |
| `investment_amount` | Yes | Total amount invested in INR, digits only | `200000` |
| `current_value` | Yes | Current holding value in INR, digits only | `260000` |
| `amc` | No | Fund house name | `HDFC` |
| `folio_or_identifier` | No | Your folio number or internal identifier | `HF12345` |
| `units` | No | Units currently held | `1800` |
| `nav` | No | Latest NAV, if known | `144.44` |
| `purchase_date` | No | Original purchase date in `YYYY-MM-DD` format | `2022-06-15` |

One row means one mutual-fund holding. Do not use commas in an amount such as `2,00,000`; write `200000` instead.

## Enter Portfolio tab

Fill one row per mutual fund:

1. **Fund scheme name** - the scheme's full name.
2. **Category** - for example `Equity - Large Cap`, `Equity - Mid Cap`, `Debt - Liquid`, `Debt - Corporate Bond`, or `Hybrid - Balanced`.
3. **Invested amount** - how much you paid in total, in INR.
4. **Current value** - today's holding value, in INR.

Use **Add another fund** for every additional holding.

## Investor profile fields

- **Risk tolerance:** choose `Low`, `Moderate`, or `High`. This enables the suitability check.
- **Investment horizon:** enter the number of years you expect to stay invested, such as `2`, `5`, or `10`. This strengthens the suitability check.

No personal account numbers, PAN, passwords, or bank details are required. Folio numbers are optional; leave them out if you prefer.
