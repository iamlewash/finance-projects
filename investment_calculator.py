
import streamlit as st

st.set_page_config(
    page_title="Investment Calculator",
    page_icon="📈",
    layout="wide"
)

st.title("Investment Growth Calculator")
st.caption("Financial Planning & Investment Analysis")

st.sidebar.header("Investment Assumptions")

principal = st.sidebar.number_input(
    "Initial investment (KSh)",
    min_value=0,
    value=100000,
    step=1000
)

rate = st.sidebar.slider(
    "Annual return (%)", 0.0, 30.0, 12.0
)

years = st.sidebar.slider(
    "Investment period (years)", 1, 40, 10
)

future_value = principal * (1 + rate / 100) ** years
profit = future_value - principal

col1, col2, col3 = st.columns(3)

col1.metric("Initial Capital", f"KSh {principal:,.2f}")
col2.metric("Future Value", f"KSh {future_value:,.2f}")
col3.metric("Total Profit", f"KSh {profit:,.2f}")

st.divider()

st.subheader("Projected Investment Growth")

growth = [
    principal * (1 + rate / 100) ** year
    for year in range(years + 1)
]

st.line_chart(growth)

st.subheader("Financial Summary")

st.write(f"Investment period: {years} years")
st.write(f"Assumed annual return: {rate}%")
st.write(f"Projected investment value: KSh {future_value:,.2f}")

st.info("This projection assumes constant annual returns, annual compounding, and no taxes or fees.")
