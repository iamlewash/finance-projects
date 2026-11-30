from decimal import Decimal

import streamlit as st


SAMPLE = {
    "current_assets": 600_000.0,
    "current_liabilities": 300_000.0,
    "total_liabilities": 750_000.0,
    "equity": 1_250_000.0,
    "net_sales": 1_800_000.0,
    "cost_of_sales": 1_080_000.0,
    "net_profit": 216_000.0,
}
AMOUNT_LIMIT = 1_000_000_000_000.0


def amount(label, key, *, signed=False):
    return st.number_input(
        label,
        key=key,
        min_value=-AMOUNT_LIMIT if signed else 0.0,
        max_value=AMOUNT_LIMIT,
        value=None,
        step=0.01,
        format="%.2f",
        required=True,
    )


def money(value):
    return f"KSh {value:,.2f}"


def show_results(figures):
    current_assets = figures["current_assets"]
    current_liabilities = figures["current_liabilities"]
    total_liabilities = figures["total_liabilities"]
    equity = figures["equity"]
    sales = figures["net_sales"]
    cost_of_sales = figures["cost_of_sales"]
    net_profit = figures["net_profit"]

    working_capital = current_assets - current_liabilities
    current_ratio = f"{current_assets / current_liabilities:,.2f}×" if current_liabilities else "N/A"
    leverage = f"{total_liabilities / equity:,.2f}×" if equity > 0 else "N/A"
    gross_profit = sales - cost_of_sales
    gross_margin = f"{gross_profit / sales:,.2%}" if sales else "N/A"
    net_margin = f"{net_profit / sales:,.2%}" if sales else "N/A"

    st.header("Results")
    liquidity_col, leverage_col, profit_col = st.columns(3)
    with liquidity_col:
        st.subheader("Liquidity")
        st.metric("Current ratio", current_ratio)
        st.metric("Working capital", money(working_capital))
    with leverage_col:
        st.subheader("Leverage")
        st.metric("Liabilities to equity", leverage)
    with profit_col:
        st.subheader("Profitability")
        st.metric("Gross profit margin", gross_margin)
        st.metric("Net profit margin", net_margin)

    if current_liabilities == 0:
        st.info("The current ratio is undefined because current liabilities are zero.")
    if equity <= 0:
        st.info("Liabilities to equity is shown when equity is positive.")
    if sales == 0:
        st.info("Profit margins are undefined because net sales are zero.")

    with st.expander("See the calculations"):
        st.markdown(
            "**Current ratio** uses current assets divided by current liabilities.  \n"
            f"{money(current_assets)} ÷ {money(current_liabilities)} → {current_ratio}\n\n"
            "**Working capital** subtracts current liabilities from current assets.  \n"
            f"{money(current_assets)} − {money(current_liabilities)} = {money(working_capital)}\n\n"
            "**Liabilities to equity** uses total liabilities divided by total equity.  \n"
            f"{money(total_liabilities)} ÷ {money(equity)} → {leverage}\n\n"
            "**Gross profit margin** uses gross profit divided by net sales.  \n"
            f"({money(sales)} − {money(cost_of_sales)}) ÷ {money(sales)} → {gross_margin}\n\n"
            "**Net profit margin** uses net profit divided by net sales.  \n"
            f"{money(net_profit)} ÷ {money(sales)} → {net_margin}"
        )


def main():
    st.set_page_config(page_title="Financial Ratio Analyzer", layout="wide")
    st.title("Financial Ratio Analyzer")
    st.write("Enter figures in Kenyan shillings from the same reporting period.")

    if st.button("Load practice figures"):
        st.session_state.update(SAMPLE)
        st.session_state.pop("ratio_results", None)

    with st.form("financial_statements", enter_to_submit=False):
        balance_col, income_col = st.columns(2)
        with balance_col:
            st.subheader("Balance sheet")
            current_assets = amount("Current assets", "current_assets")
            current_liabilities = amount("Current liabilities", "current_liabilities")
            total_liabilities = amount("Total liabilities", "total_liabilities")
            equity = amount("Total equity", "equity", signed=True)
        with income_col:
            st.subheader("Income statement")
            net_sales = amount("Net sales", "net_sales")
            cost_of_sales = amount("Cost of sales", "cost_of_sales")
            net_profit = amount("Net profit or loss", "net_profit", signed=True)
            st.caption("Enter cost of sales as a positive amount and a net loss as a negative amount.")
        submitted = st.form_submit_button("Calculate ratios", type="primary")

    if submitted:
        entries = {
            "current_assets": current_assets,
            "current_liabilities": current_liabilities,
            "total_liabilities": total_liabilities,
            "equity": equity,
            "net_sales": net_sales,
            "cost_of_sales": cost_of_sales,
            "net_profit": net_profit,
        }
        st.session_state.pop("ratio_results", None)
        if any(value is None for value in entries.values()):
            st.error("Complete all seven fields. Enter 0 for an actual zero balance.")
        elif current_liabilities > total_liabilities:
            st.error("Current liabilities cannot exceed total liabilities. Check the figures from your balance sheet.")
        else:
            st.session_state["ratio_results"] = {
                name: Decimal(str(value)) for name, value in entries.items()
            }

    if "ratio_results" in st.session_state:
        show_results(st.session_state["ratio_results"])


if __name__ == "__main__":
    main()
