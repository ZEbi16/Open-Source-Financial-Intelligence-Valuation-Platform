from __future__ import annotations

import pandas as pd
import streamlit as st

from openvalue.valuation import (
    DCFInputs,
    calculate_dcf,
    calculate_ev_ebitda_value,
    calculate_sensitivity,
)

st.set_page_config(page_title="OpenValue | Equity Research", page_icon="📈", layout="wide")

st.title("OpenValue")
st.caption("Open-source company valuation toolkit · Transparent models for independent investors")

st.info(
    "The starting values below are illustrative examples, not live market data. "
    "Replace them with verified company financials before using the model. "
    "OpenValue is an analytical tool, not investment advice."
)

with st.sidebar:
    st.header("Company assumptions")
    company_name = st.text_input("Company name", "Example Company")
    currency = st.selectbox("Currency", ["USD", "EUR", "GBP", "SGD", "CAD", "AUD"], index=0)
    st.caption("All financial amounts are entered in millions of the selected currency.")

    st.subheader("Operating assumptions")
    revenue = st.number_input("Latest annual revenue (m)", min_value=0.01, value=1_000.0, step=25.0)
    revenue_growth = st.slider("Annual revenue growth", -50.0, 100.0, 8.0, 1.0) / 100
    ebitda_margin = st.slider("EBITDA margin", -20.0, 60.0, 22.0, 0.5) / 100
    da_pct = st.slider("D&A as % of revenue", 0.0, 20.0, 4.0, 0.5) / 100
    capex_pct = st.slider("Capex as % of revenue", 0.0, 30.0, 5.0, 0.5) / 100
    nwc_pct = st.slider("Working capital investment on incremental revenue", 0.0, 50.0, 10.0, 1.0) / 100
    tax_rate = st.slider("Tax rate", 0.0, 50.0, 25.0, 0.5) / 100

    st.subheader("Capital structure & discount rate")
    wacc = st.slider("WACC", 2.0, 30.0, 9.0, 0.25) / 100
    terminal_growth = st.slider("Terminal growth", -2.0, 8.0, 2.5, 0.25) / 100
    net_debt = st.number_input("Net debt (m)", value=150.0, step=10.0)
    shares = st.number_input("Diluted shares outstanding (m)", min_value=0.01, value=100.0, step=1.0)
    forecast_years = st.slider("Explicit forecast period", 3, 10, 5)

try:
    inputs = DCFInputs(
        revenue_m=revenue,
        revenue_growth=revenue_growth,
        ebitda_margin=ebitda_margin,
        da_pct_revenue=da_pct,
        capex_pct_revenue=capex_pct,
        nwc_pct_incremental_revenue=nwc_pct,
        tax_rate=tax_rate,
        wacc=wacc,
        terminal_growth=terminal_growth,
        net_debt_m=net_debt,
        shares_m=shares,
        forecast_years=forecast_years,
    )
    result = calculate_dcf(inputs)
except ValueError as exc:
    st.error(f"Check your assumptions: {exc}")
    st.stop()

st.subheader(f"Valuation overview · {company_name}")
col1, col2, col3, col4 = st.columns(4)
col1.metric("DCF value per share", f"{currency} {result.value_per_share:,.2f}")
col2.metric("Enterprise value", f"{currency} {result.enterprise_value_m:,.1f}m")
col3.metric("Equity value", f"{currency} {result.equity_value_m:,.1f}m")
col4.metric("PV of terminal value", f"{currency} {result.pv_terminal_value_m:,.1f}m")

left, right = st.columns([1.15, 0.85])
with left:
    st.subheader("Projected free cash flow")
    chart_data = result.forecast.set_index("Year")[["Revenue (m)", "Free cash flow (m)"]]
    st.line_chart(chart_data)
with right:
    st.subheader("DCF forecast")
    display_forecast = result.forecast.copy()
    money_columns = [c for c in display_forecast.columns if c.endswith("(m)")]
    st.dataframe(
        display_forecast.style.format({**{c: "{:,.1f}" for c in money_columns}, "Discount factor": "{:.3f}"}),
        use_container_width=True,
        hide_index=True,
    )

st.subheader("Valuation sensitivity")
st.write("Implied value per share under different WACC and terminal-growth assumptions.")
wacc_grid = [max(0.01, wacc + delta / 100) for delta in (-2, -1, 0, 1, 2)]
growth_grid = [terminal_growth + delta / 100 for delta in (-1, -0.5, 0, 0.5, 1)]
sensitivity = calculate_sensitivity(inputs, wacc_grid, growth_grid)
st.dataframe(
    sensitivity.style.format(lambda value: "—" if pd.isna(value) else f"{currency} {value:,.2f}"),
    use_container_width=True,
)

with st.expander("Quick comparable valuation · EV / EBITDA"):
    st.write("A simple multiples cross-check. Select a multiple based on your own comparable-company research.")
    c1, c2 = st.columns(2)
    with c1:
        latest_ebitda = st.number_input("Latest EBITDA (m)", min_value=0.0, value=revenue * ebitda_margin, step=5.0)
    with c2:
        multiple = st.number_input("EV / EBITDA multiple", min_value=0.1, value=12.0, step=0.5)
    if st.button("Calculate multiples value"):
        implied_price = calculate_ev_ebitda_value(latest_ebitda, multiple, net_debt, shares)
        st.metric("Implied value per share", f"{currency} {implied_price:,.2f}")

st.divider()
st.caption(
    "Methodology note: this simplified unlevered DCF uses EBIT less cash taxes, plus D&A, "
    "less capital expenditure and incremental working-capital investment. It assumes a "
    "constant growth rate and EBITDA margin over the explicit forecast period. Validate inputs "
    "and adapt assumptions to the company and industry."
)
st.caption("OpenValue · Community-driven financial research infrastructure")
