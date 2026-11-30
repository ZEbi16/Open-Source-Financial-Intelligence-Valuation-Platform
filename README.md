# OpenValue

**Open-source company valuation tools for independent investors.**

OpenValue is an early-stage, community-oriented project for transparent financial analysis. This first MVP provides an interactive discounted cash flow (DCF) model, a WACC / terminal-growth sensitivity table, and a simple EV / EBITDA valuation cross-check.

The goal is to make valuation methods easier to inspect, understand, reproduce, and build upon. The project is intentionally modular so that financial data connectors, portfolio analytics, screeners, and research workflows can be added over time.

> **Important:** The application starts with illustrative assumptions. It does not fetch live prices or financial statements. Replace all example inputs with verified data before using the output. OpenValue is an educational and analytical tool, not investment advice.

## Features in this MVP

- Interactive company assumptions through a Streamlit web interface.
- Unlevered free cash flow forecasts based on revenue, EBITDA margin, D&A, taxes, capital expenditure, and incremental working capital.
- Enterprise value, equity value, and implied value per share.
- WACC / terminal-growth sensitivity analysis.
- EV / EBITDA multiple cross-check.
- A separate, tested Python valuation module that can be reused by other applications.
- Automated tests through GitHub Actions.

## Quick start

You need Python 3.10 or newer.

```bash
# 1. Clone your repository
git clone https://github.com/YOUR-USERNAME/openvalue.git
cd openvalue

# 2. Create and activate a virtual environment
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
 # .venv\Scripts\Activate.ps1

# 3. Install the project
python -m pip install --upgrade pip
pip install -e ".[dev]"

# 4. Run the tests
pytest

# 5. Launch the web app
streamlit run app.py
```

Streamlit will print a local address (normally `http://localhost:8501`) that you can open in your browser.

## How the DCF works

The model forecasts unlevered free cash flow (UFCF):

```text
Revenue_t        = Revenue_(t-1) × (1 + revenue growth)
EBITDA_t         = Revenue_t × EBITDA margin
D&A_t            = Revenue_t × D&A percentage
EBIT_t           = EBITDA_t − D&A_t
Cash taxes_t     = max(0, EBIT_t) × tax rate
Capex_t          = Revenue_t × capex percentage
Change in NWC_t  = max(0, change in revenue) × NWC investment percentage
UFCF_t           = EBIT_t − cash taxes_t + D&A_t − Capex_t − Change in NWC_t

Terminal value   = UFCF_last × (1 + terminal growth) / (WACC − terminal growth)
Enterprise value = PV(explicit UFCF) + PV(terminal value)
Equity value     = Enterprise value − net debt
Value per share  = Equity value / diluted shares
```

The model requires WACC to be greater than the terminal growth rate. Cash taxes are floored at zero in this simplified implementation; tax-loss carryforwards and tax benefits from losses are not modeled. Assumptions remain constant throughout the explicit forecast period in this first version.

## Project structure

```text
openvalue/
├── app.py                      # Streamlit user interface
├── src/openvalue/
│   ├── __init__.py
│   └── valuation.py             # DCF, sensitivity, EV/EBITDA calculations
├── tests/
│   └── test_valuation.py
├── .github/workflows/tests.yml  # Run tests on pushes and pull requests
├── pyproject.toml
├── requirements.txt
├── LICENSE
└── README.md
```

## Roadmap

- [ ] CSV import for historical financial statements.
- [ ] Optional market-data providers with clear source attribution and timestamps.
- [ ] Historical financial statement normalization and key fundamental ratios.
- [ ] Comparable-company analysis with editable peer groups.
- [ ] Scenario builder with bull, base, and bear cases.
- [ ] Portfolio tracking and risk metrics.
- [ ] More robust DCF features: changing yearly assumptions, tax-loss handling, mid-year convention, and explicit debt / cash treatment.
- [ ] Documentation explaining model assumptions and limitations.

Contributions, bug reports, model reviews, and suggestions are welcome. For financial calculations, please include a source or explanation for the methodology and add tests where possible.

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Add or update tests for your changes.
4. Run `pytest` before opening a pull request.
5. Explain the motivation, methodology, and any assumptions in the pull request.

## License

MIT. See [LICENSE](LICENSE).
