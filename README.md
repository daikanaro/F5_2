# F5_2

## Short-Term Options Field Manual

An interactive, self-contained educational page about short-term options trading
(weeklies / 0DTE), plus the Python reference implementation used to verify its math.

| File | What it is |
|---|---|
| `options-field-manual.html` | Six-chapter interactive guide: live Black-Scholes pricing explorer, gamma/theta decay charts, strategy payoff lab (spreads, straddle, iron condor), earnings IV-crush simulator, and a Monte Carlo position-sizing engine. No dependencies — open it in any browser. |
| `reference_math.py` | Reference Black-Scholes Greeks + position-sizing Monte Carlo (`python3 reference_math.py`). The page's JavaScript self-tests against these values. |

Everything on the page is computed live in the browser. Educational material,
not financial advice: prices are Black-Scholes ideals (4% risk-free rate, no
dividends); real markets add spreads, slippage, assignment and gap risk.
