import streamlit as st
import pandas as pd
import plotly.express as px
import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from sklearn.linear_model import LinearRegression
import hashlib
from database import add_transaction

st.set_page_config(
    page_title="FinSight AI",
    page_icon="💰",
    layout="wide"
)

st.markdown("""
<style>
h1 {
    color: #1E88E5;
}
</style>
""", unsafe_allow_html=True)

USERS_FILE = "users.csv"

if not os.path.exists(USERS_FILE):
    users = pd.DataFrame(
        columns=["Username", "Password"]
    )
    users.to_csv(
        USERS_FILE,
        index=False
    )

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

FILE_NAME = "transactions.csv"

if not os.path.exists(FILE_NAME):
    df = pd.DataFrame(
        columns=["Date", "Type", "Category", "Amount"]
    )
    df.to_csv(FILE_NAME, index=False)

df = pd.read_csv(FILE_NAME)
if not st.session_state.logged_in:

    st.title("🔐 FinSight AI")
    st.info(
    "Welcome to FinSight AI - Your Personal Finance Intelligence Platform"
)

    option = st.radio(
        "Choose",
        ["Login", "Sign Up"]
    )

    username = st.text_input("Username")

    password = st.text_input(
        "Password",
        type="password"
    )

    if option == "Login":

        if st.button("Login"):

            users = pd.read_csv(USERS_FILE)

            valid = users[
                (users["Username"] == username)
                &
                (users["Password"] == password)
            ]
            if len(valid) > 0:

                 st.session_state.logged_in = True
                 st.session_state.username = username

                 st.rerun()

            else:

                st.error(
                    "Invalid Username or Password"
                )

    else:

        if st.button("Create Account"):

            users = pd.read_csv(
                USERS_FILE
            )

            new_user = pd.DataFrame({
                "Username": [username],
                "Password": [password]
            })

            users = pd.concat(
                [users, new_user],
                ignore_index=True
            )

            users.to_csv(
                USERS_FILE,
                index=False
            )

            st.success(
                "Account Created Successfully!"
            )

    st.stop()
# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("💰 FinSight AI")
st.sidebar.success("Logged In")
if st.sidebar.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.rerun()
page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Transaction",
        "Analytics",
        "Predictions",
        "Goals",
        "Budget Planner",
        "Smart Alerts",
        "Reports",
        "About Project"
    ]
)
# ==================================================
# DASHBOARD
# ==================================================

if page == "Dashboard":

    st.title("💰 FinSight AI")
    st.subheader("AI Powered Personal Finance Advisor")

    income = df[df["Type"] == "Income"]["Amount"].sum()
    expense = df[df["Type"] == "Expense"]["Amount"].sum()
    savings = income - expense

    if income > 0:
        savings_rate = (savings / income) * 100
    else:
        savings_rate = 0

    health_score = min(100, round(savings_rate * 2))

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Income", f"₹{income:,.0f}")
    col2.metric("Total Expense", f"₹{expense:,.0f}")
    col3.metric("Total Savings", f"₹{savings:,.0f}")
    col4.metric("Health Score", f"{health_score}/100")

    st.markdown("---")

    st.subheader("🤖 AI Insights")

    if expense > income:
        st.error("Warning: Expenses are higher than income.")
    elif savings_rate > 30:
        st.success("Excellent! Your savings rate is healthy.")
    else:
        st.warning("Try to increase your monthly savings.")

    st.markdown("---")

    st.subheader("Recent Transactions")

    st.dataframe(
        df,
        use_container_width=True
    )

# ==================================================
# ADD TRANSACTION
# ==================================================

elif page == "Add Transaction":

    st.title("➕ Add Transaction")

    with st.form("transaction_form"):

        date = st.date_input("Date")

        transaction_type = st.selectbox(
            "Transaction Type",
            ["Income", "Expense"]
        )

        category = st.selectbox(
            "Category",
            [
                "Salary",
                "Food",
                "Travel",
                "Shopping",
                "Entertainment",
                "Bills",
                "Other"
            ]
        )

        amount = st.number_input(
            "Amount",
            min_value=0.0,
            step=100.0
        )

        submit = st.form_submit_button(
            "Save Transaction"
        )

        if submit:

            new_row = pd.DataFrame({
                "Date": [date],
                "Type": [transaction_type],
                "Category": [category],
                "Amount": [amount]
            })

            df = pd.concat(
                [df, new_row],
                ignore_index=True
            )

            df.to_csv(
                FILE_NAME,
                index=False
            )
            add_transaction(
               st.session_state.username,
               str(date),
               transaction_type,
               category,
               amount
            )
            
          
            st.success(
                "Transaction Added Successfully!"
            )

# ==================================================
# ANALYTICS
# ==================================================

elif page == "Analytics":

    st.title("📊 Financial Analytics")

    expense_df = df[df["Type"] == "Expense"]

    if len(expense_df) > 0:

        st.subheader(
            "Expenses by Category"
        )

        category_expense = (
            expense_df
            .groupby("Category")["Amount"]
            .sum()
            .reset_index()
        )

        fig1 = px.bar(
            category_expense,
            x="Category",
            y="Amount",
            title="Expenses by Category"
        )

        st.plotly_chart(
            fig1,
            use_container_width=True
        )

        st.subheader(
            "Expense Distribution"
        )

        fig2 = px.pie(
            category_expense,
            names="Category",
            values="Amount",
            title="Expense Distribution"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        df["Date"] = pd.to_datetime(df["Date"])

        monthly_expense = (
            df[df["Type"] == "Expense"]
            .groupby(
                df["Date"].dt.to_period("M")
            )["Amount"]
            .sum()
            .reset_index()
        )

        monthly_expense["Date"] = (
            monthly_expense["Date"]
            .astype(str)
        )

        fig3 = px.line(
            monthly_expense,
            x="Date",
            y="Amount",
            title="Monthly Expense Trend",
            markers=True
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

    else:
        st.warning(
            "No expense data available."
        )

# ==================================================
# PREDICTIONS
# ==================================================

elif page == "Predictions":

    st.title("🔮 Expense Prediction")

    expense_df = df[df["Type"] == "Expense"].copy()

    if len(expense_df) >= 3:

        expense_df["Date"] = pd.to_datetime(
            expense_df["Date"]
        )

        monthly_expense = (
            expense_df
            .groupby(
                expense_df["Date"].dt.to_period("M")
            )["Amount"]
            .sum()
            .reset_index()
        )

        monthly_expense["Month_Number"] = range(
            1,
            len(monthly_expense) + 1
        )

        X = monthly_expense[
            ["Month_Number"]
        ]

        y = monthly_expense["Amount"]

        model = LinearRegression()

        model.fit(X, y)

        next_month = len(
            monthly_expense
        ) + 1

        predicted_expense = model.predict(
            [[next_month]]
        )

        st.metric(
            "Predicted Next Month Expense",
            f"₹{predicted_expense[0]:,.0f}"
        )

        st.subheader(
            "Historical Monthly Expenses"
        )

        st.line_chart(
            monthly_expense["Amount"]
        )

        st.subheader(
            "AI Recommendation"
        )

        avg_expense = (
            monthly_expense["Amount"]
            .mean()
        )

        if predicted_expense[0] > avg_expense:
            st.warning(
                "Expenses may increase next month. Consider reducing unnecessary spending."
            )
        else:
            st.success(
                "Expenses appear stable for next month."
            )

    else:

        st.info(
            "Add expense data from at least 3 different months to enable prediction."
        )
elif page == "Goals":

    st.title("🎯 Savings Goal")

    goal = st.number_input(
        "Enter Savings Goal",
        min_value=1000
    )

    income = df[df["Type"] == "Income"]["Amount"].sum()
    expense = df[df["Type"] == "Expense"]["Amount"].sum()

    savings = income - expense

    progress = min(
        savings / goal,
        1.0
    )

    st.progress(progress)

    st.write(
        f"Current Savings: ₹{savings:,.0f}"
    )

    st.write(
        f"Goal: ₹{goal:,.0f}"
    )
    # ==================================================
# BUDGET PLANNER
# ==================================================

elif page == "Budget Planner":

    st.title("💸 Budget Planner")

    food_budget = st.number_input(
        "Food Budget",
        value=5000
    )

    travel_budget = st.number_input(
        "Travel Budget",
        value=4000
    )

    shopping_budget = st.number_input(
        "Shopping Budget",
        value=7000
    )

    food_spent = df[
        (df["Type"] == "Expense") &
        (df["Category"] == "Food")
    ]["Amount"].sum()

    travel_spent = df[
        (df["Type"] == "Expense") &
        (df["Category"] == "Travel")
    ]["Amount"].sum()

    shopping_spent = df[
        (df["Type"] == "Expense") &
        (df["Category"] == "Shopping")
    ]["Amount"].sum()

    st.subheader("Food")

    st.progress(
        min(food_spent / food_budget, 1.0)
    )

    st.write(
        f"₹{food_spent:,.0f} / ₹{food_budget:,.0f}"
    )

    st.subheader("Travel")

    st.progress(
        min(travel_spent / travel_budget, 1.0)
    )

    st.write(
        f"₹{travel_spent:,.0f} / ₹{travel_budget:,.0f}"
    )

    st.subheader("Shopping")

    st.progress(
        min(shopping_spent / shopping_budget, 1.0)
    )

    st.write(
        f"₹{shopping_spent:,.0f} / ₹{shopping_budget:,.0f}"
    )
    # ==================================================
# SMART ALERTS
# ==================================================

elif page == "Smart Alerts":

    st.title("🚨 Smart Spending Alerts")

    expense_df = df[df["Type"] == "Expense"]

    categories = expense_df["Category"].unique()

    alerts_found = False

    for category in categories:

        category_data = expense_df[
            expense_df["Category"] == category
        ]["Amount"]

        if len(category_data) > 2:

            avg = category_data.mean()

            latest = category_data.iloc[-1]

            if latest > avg * 2:

                alerts_found = True

                st.error(
                    f"Unusual spending detected in {category}. "
                    f"Latest expense ₹{latest:,.0f} is much higher than average ₹{avg:,.0f}."
                )

    if not alerts_found:

        st.success(
            "No unusual spending detected."
        )
        # ==================================================
# REPORTS
# ==================================================
elif page == "Reports":

    st.title("📄 Financial Reports")

    income = df[df["Type"] == "Income"]["Amount"].sum()
    expense = df[df["Type"] == "Expense"]["Amount"].sum()
    savings = income - expense

    if income > 0:
        savings_rate = (savings / income) * 100
    else:
        savings_rate = 0

    health_score = min(100, round(savings_rate * 2))

    if st.button("Generate PDF Report"):

        pdf_file = "financial_report.pdf"

        doc = SimpleDocTemplate(pdf_file)

        styles = getSampleStyleSheet()

        content = []

        content.append(
            Paragraph(
                "FinSight AI Financial Report",
                styles["Title"]
            )
        )

        content.append(Spacer(1, 12))

        content.append(
            Paragraph(
                f"Total Income: ₹{income:,.0f}",
                styles["BodyText"]
            )
        )

        content.append(
            Paragraph(
                f"Total Expense: ₹{expense:,.0f}",
                styles["BodyText"]
            )
        )

        content.append(
            Paragraph(
                f"Total Savings: ₹{savings:,.0f}",
                styles["BodyText"]
            )
        )

        content.append(
            Paragraph(
                f"Health Score: {health_score}/100",
                styles["BodyText"]
            )
        )

        doc.build(content)

        st.success(
            "PDF Report Generated Successfully!"
        )

        with open(pdf_file, "rb") as file:
            st.download_button(
                label="📥 Download Report",
                data=file,
                file_name="financial_report.pdf",
                mime="application/pdf"
            )
# ==================================================
# ABOUT PROJECT
# ==================================================

elif page == "About Project":

    st.title("ℹ️ About FinSight AI")

    st.write("""
    ### Technologies Used

    - Python
    - Streamlit
    - Pandas
    - Plotly
    - Scikit-Learn
    - ReportLab

    ### Features

    - User Login & Signup
    - Expense Tracking
    - Budget Planner
    - Expense Prediction
    - Smart Spending Alerts
    - PDF Report Generation
    """)
   
# ==================================================
# FOOTER
# ==================================================

st.markdown("---")

st.caption(
    "FinSight AI | Personal Finance Advisor"
)