
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Loan Repayment Analyzer",
    page_icon="🏦",
    layout="wide"
)

st.title("Loan Repayment Analyzer")
st.caption("Debt Financing & Credit Analysis")

# LOAN INPUTS

st.sidebar.header("Loan Assumptions")

principal = st.sidebar.number_input(
    "Loan amount (KSh)",
    min_value=1000,
    value=1000000,
    step=10000
)

annual_rate = st.sidebar.slider(
    "Annual interest rate (%)",
    0.0, 30.0, 14.0
)

years = st.sidebar.slider(
    "Repayment period (years)",
    1, 30, 5
)

# FINANCIAL CALCULATIONS

monthly_rate = annual_rate / 1200
months = years * 12

if monthly_rate == 0:
    monthly_payment = principal / months
else:
    monthly_payment = (
        principal * monthly_rate
        / (1 - (1 + monthly_rate) ** -months)
    )

total_payment = monthly_payment * months
total_interest = total_payment - principal

# KEY FINANCIAL METRICS

col1, col2, col3 = st.columns(3)

col1.metric(
    "Monthly Repayment",
    f"KSh {monthly_payment:,.2f}"
)

col2.metric(
    "Total Interest",
    f"KSh {total_interest:,.2f}"
)

col3.metric(
    "Total Repayment",
    f"KSh {total_payment:,.2f}"
)

st.divider()

# AMORTIZATION SCHEDULE

balance = principal
schedule = []

for month in range(1, months + 1):

    interest = balance * monthly_rate

    principal_paid = monthly_payment - interest

    balance = max(0, balance - principal_paid)

    schedule.append({
        "Month": month,
        "Monthly Payment": round(monthly_payment, 2),
        "Principal Paid": round(principal_paid, 2),
        "Interest Paid": round(interest, 2),
        "Remaining Balance": round(balance, 2)
    })

df = pd.DataFrame(schedule)

# FINANCIAL CHARTS

st.subheader("Outstanding Loan Balance")

st.line_chart(
    df,
    x="Month",
    y="Remaining Balance"
)

st.subheader("Principal vs Interest Payments")

st.bar_chart(
    df,
    x="Month",
    y=["Principal Paid", "Interest Paid"]
)

# REPAYMENT TABLE

st.subheader("Loan Amortization Schedule")

st.dataframe(
    df,
    hide_index=True
)

# DOWNLOADABLE REPORT

st.download_button(
    label="Download Repayment Schedule",
    data=df.to_csv(index=False),
    file_name="loan_repayment_schedule.csv",
    mime="text/csv"
)

st.info(
    "This model assumes fixed interest rates, "
    "monthly repayments and no additional fees."
)
