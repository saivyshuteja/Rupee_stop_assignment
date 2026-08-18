# Representative output

The supplied `data/sample/concentrated_portfolio.json` produces a concise, evidence-backed response rather than a portfolio restatement. Its highest-priority findings are:

1. **High concentration** - the HDFC scheme is 72.1% of current value (calculated from submitted values).
2. **Suitability signal** - 91.5% estimated equity exposure conflicts with a low risk tolerance and two-year horizon.
3. **Overlap signal** - HDFC and SBI demonstrate 25% overlap using data explicitly marked **DEMO DATA**.
4. **Risk characteristic** - composition is assessed as high risk; this is explicitly a composition proxy, not a volatility forecast.
5. **Performance context** - 24.3% reported absolute return; no benchmark or CAGR claim is made without dated NAV history.

Every result includes an evidence source, calculation identifier, confidence, limitations, and a non-prescriptive next step. The API marks the output as `partial` when fund metadata or NAV history is unavailable.
