# Finance Projects

Four Streamlit apps for exploring personal finance and financial statement analysis in Kenyan shillings.

| Project | What it does | Launch command |
| --- | --- | --- |
| Investment Growth Calculator | Projects the value of an investment with annual compounding. | `python -m streamlit run investment_calculator.py` |
| Loan Repayment Analyzer | Calculates monthly payments, charts the balance, and exports an amortization schedule. | `python -m streamlit run loan_calculator.py` |
| Budget & Cash Flow Tracker | Records income and expenses, compares spending with a monthly budget, and exports transactions. | `python -m streamlit run budget_tracker.py` |
| Financial Ratio Analyzer | Calculates liquidity, leverage, and profitability measures from a balance sheet and income statement. | `python -m streamlit run financial_ratio_analyzer.py` |

## Run in PyCharm on Windows

1. Open this folder in PyCharm and select a Python 3.14 interpreter.
2. In the PyCharm terminal, run `python -m pip install -r requirements.txt`.
3. Run the launch command in the table for the app you want to open. Streamlit prints the local URL.

## Try the budget tracker

1. Open **Add a transaction** and record KSh 50,000 as salary.
2. Switch the type to **Expense** and record KSh 15,000 for housing and KSh 8,000 for food in the same month.
3. Open **Monthly spending budget** and set a KSh 30,000 limit.
4. Check that expenses are KSh 23,000, net cash flow is KSh 27,000, and KSh 7,000 of your budget remains. Use the sidebar to switch months and **Download transactions CSV** to export the selected month.

The cash flow formula is **income minus expenses**. Budget remaining is **the spending limit minus expenses**.

The tracker saves entries and monthly budgets to `data/budget.sqlite3` on the computer running Streamlit. Git ignores this folder so the repository contains the application code and instructions.

## Try the financial ratio analyzer

1. Select **Load practice figures**, then **Calculate ratios**.
2. Check for a current ratio of **2.00×**, working capital of **KSh 300,000.00**, liabilities to equity of **0.60×**, gross profit margin of **40.00%**, and net profit margin of **12.00%**.
3. Open **See the calculations** to review the formulas and substituted values. Then replace the practice figures with values from one reporting period and calculate again.

Formula references are available in OpenStax’s [working capital](https://openstax.org/books/principles-finance/pages/19-1-what-is-working-capital), [liabilities to equity](https://openstax.org/books/introduction-business/pages/14-key-terms), [gross profit margin](https://openstax.org/books/principles-financial-accounting/pages/6-key-terms), and [net profit margin](https://openstax.org/books/principles-managerial-accounting/pages/a-financial-statement-analysis) materials.
