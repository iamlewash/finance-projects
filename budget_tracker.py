from contextlib import closing
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import sqlite3

import pandas as pd
import streamlit as st


DATABASE_PATH = Path(__file__).resolve().parent / "data" / "budget.sqlite3"
CATEGORIES = {
    "Income": ("Salary", "Business", "Freelance", "Other income"),
    "Expense": ("Housing", "Food", "Transport", "Utilities", "Education", "Health", "Other expenses"),
}


def connect_database():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY,
            posted_on TEXT NOT NULL,
            kind TEXT NOT NULL CHECK (kind IN ('Income', 'Expense')),
            category TEXT NOT NULL,
            amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
            note TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS budgets (
            month TEXT PRIMARY KEY,
            limit_cents INTEGER NOT NULL CHECK (limit_cents >= 0)
        );
        """
    )
    return connection


def to_cents(amount):
    return int((Decimal(str(amount)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def format_money(cents):
    return f"KSh {Decimal(cents) / 100:,.2f}"


def safe_csv_note(note):
    if note.lstrip().startswith(("=", "+", "-", "@")) or note.startswith(("\t", "\r", "\n")):
        return "'" + note
    return note


def add_transaction(connection, today):
    with st.expander("Add a transaction"):
        kind = st.radio("Type", list(CATEGORIES), horizontal=True)
        with st.form("transaction", enter_to_submit=False):
            posted_on = st.date_input("Date", value=today)
            category = st.selectbox("Category", CATEGORIES[kind], key=f"category_{kind}")
            amount = st.number_input(
                "Amount (KSh)", min_value=0.01, max_value=1_000_000_000.0,
                value=None, step=0.01, format="%.2f",
                placeholder="Enter an amount", required=True,
            )
            note = st.text_input("Note (optional)", max_chars=200)
            submitted = st.form_submit_button("Save transaction", type="primary")

        if submitted:
            if amount is None:
                st.error("Enter a transaction amount.")
                return
            amount_cents = to_cents(amount)
            with connection:
                connection.execute(
                    """
                    INSERT INTO transactions (posted_on, kind, category, amount_cents, note)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (posted_on.isoformat(), kind, category, amount_cents, note.strip()),
                )
            st.session_state["report_month"] = posted_on.replace(day=1)
            st.success(f"Saved {kind.lower()} of {format_money(amount_cents)}.")


def show_report(connection, month):
    month_key = month.strftime("%Y-%m")
    rows = connection.execute(
        """
        SELECT posted_on, kind, category, amount_cents, note
        FROM transactions
        WHERE posted_on LIKE ?
        ORDER BY posted_on DESC, id DESC
        """,
        (f"{month_key}-%",),
    ).fetchall()
    expenses_by_category = {}
    income = 0
    for _, kind, category, amount_cents, _ in rows:
        if kind == "Income":
            income += amount_cents
        else:
            expenses_by_category[category] = expenses_by_category.get(category, 0) + amount_cents
    expenses = sum(expenses_by_category.values())

    st.header(month.strftime("%B %Y"))
    income_col, expenses_col, net_col = st.columns(3)
    income_col.metric("Income", format_money(income))
    expenses_col.metric("Expenses", format_money(expenses))
    net_col.metric("Net cash flow", format_money(income - expenses))

    budget = connection.execute(
        "SELECT limit_cents FROM budgets WHERE month = ?", (month_key,)
    ).fetchone()
    with st.expander("Monthly spending budget"):
        with st.form(f"budget_{month_key}", enter_to_submit=False):
            limit = st.number_input(
                "Expense limit (KSh)", min_value=0.0, max_value=1_000_000_000.0,
                value=budget[0] / 100 if budget else None, step=0.01, format="%.2f",
                key=f"expense_limit_{month_key}",
                placeholder="Enter your monthly limit", required=True,
            )
            save_budget = st.form_submit_button("Save budget")
        if save_budget and limit is None:
            st.error("Enter a monthly spending limit.")
        elif save_budget:
            budget = (to_cents(limit),)
            with connection:
                connection.execute(
                    """
                    INSERT INTO budgets (month, limit_cents) VALUES (?, ?)
                    ON CONFLICT(month) DO UPDATE SET limit_cents = excluded.limit_cents
                    """,
                    (month_key, budget[0]),
                )
            st.success(f"Saved spending limit of {format_money(budget[0])}.")
    if budget:
        remaining = budget[0] - expenses
        status = "Budget remaining" if remaining >= 0 else "Over budget"
        st.metric(status, format_money(abs(remaining)), help=f"Monthly budget: {format_money(budget[0])}")

    if expenses_by_category:
        st.subheader("Spending by category")
        categories = pd.Series(
            {category: cents / 100 for category, cents in expenses_by_category.items()},
            name="Amount (KSh)",
        )
        st.bar_chart(categories.sort_values(ascending=False))

    if not rows:
        st.info("No transactions this month. Add income or an expense to get started.")
        return

    st.subheader("Transactions")
    transactions = pd.DataFrame(
        [(posted_on, kind, category, cents / 100, note) for posted_on, kind, category, cents, note in rows],
        columns=["Date", "Type", "Category", "Amount (KSh)", "Note"],
    )
    st.dataframe(
        transactions,
        hide_index=True,
        column_config={"Amount (KSh)": st.column_config.NumberColumn(format="%.2f")},
    )
    export = transactions.assign(Note=transactions["Note"].map(safe_csv_note))
    st.download_button(
        "Download transactions CSV",
        export.to_csv(index=False, float_format="%.2f"),
        file_name=f"transactions-{month_key}.csv",
        mime="text/csv",
    )


def main():
    st.set_page_config(page_title="Budget & Cash Flow Tracker", layout="wide")
    st.title("Budget & Cash Flow Tracker")
    today = date.today()
    st.session_state.setdefault("report_month", today.replace(day=1))

    with closing(connect_database()) as connection:
        add_transaction(connection, today)
        selected_date = st.sidebar.date_input(
            "Reporting month (choose any date in the month)",
            value=None,
            key="report_month",
        )
        show_report(connection, (selected_date or today).replace(day=1))


if __name__ == "__main__":
    main()
