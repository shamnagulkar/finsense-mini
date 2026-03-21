import streamlit as st
import pandas as pd
import pickle
import plotly.express as px
import plotly.graph_objects as go
from sklearn.pipeline import Pipeline

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FinSense — Smart Expense Analyzer",
    page_icon="💰",
    layout="wide"
)

# ── Load Model ────────────────────────────────────────────────────────────────
@st.cache_resource
def load_model():
    with open("model.pkl", "rb") as f:
        return pickle.load(f)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
    <h1 style='text-align:center; color:#4CAF50;'>💰 FinSense</h1>
    <h4 style='text-align:center; color:gray;'>AI-Powered Personal Expense Analyzer</h4>
    <hr>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.header("📂 Upload Your Transactions")
uploaded_file = st.sidebar.file_uploader(
    "Upload CSV (date, description, amount)",
    type=["csv"]
)
st.sidebar.markdown("---")
st.sidebar.markdown("**CSV Format:**")
st.sidebar.code("date, description, amount\n2024-01-15, Zomato order, 350\n2024-01-16, Uber ride, 120")

# ── Sample CSV Download ───────────────────────────────────────────────────────
sample_data = """date,description,amount
2024-01-05,Zomato order,350
2024-01-06,Uber ride,120
2024-01-07,Netflix subscription,199
2024-01-08,Amazon purchase,850
2024-01-10,Electricity bill,1200
2024-01-12,Swiggy delivery,280
2024-01-14,Gym membership,500
2024-01-15,Spotify premium,119
2024-01-17,Flipkart order,1500
2024-01-18,Metro card recharge,200
2024-01-20,Dominos pizza,450
2024-01-22,PharmEasy order,320
2024-01-24,Udemy course,800
2024-01-26,Mobile recharge,299
2024-01-28,Ola cab,180
"""
st.sidebar.download_button(
    "⬇️ Download Sample CSV",
    sample_data,
    "sample_transactions.csv",
    "text/csv"
)
st.sidebar.markdown("*Fill this template with your own transactions and upload!*")

# ── Demo Data Button ──────────────────────────────────────────────────────────
use_demo = st.sidebar.button("🎯 Use Demo Data")

# ── Load Data ─────────────────────────────────────────────────────────────────
df = None

if uploaded_file:
    df = pd.read_csv(uploaded_file)
elif use_demo:
    df = pd.read_csv("transactions.csv")

if df is not None:
    model = load_model()

    df.columns = df.columns.str.lower().str.strip()

    # ── Flexible column mapping ───────────────────────────────────────────────
    column_map = {}
    for col in df.columns:
        if any(x in col for x in ["date", "txn date", "transaction date", "value date"]):
            column_map[col] = "date"
        elif any(x in col for x in ["description", "narration", "particulars", "details", "remarks", "merchant"]):
            column_map[col] = "description"
        elif any(x in col for x in ["amount", "debit", "withdrawal", "inr"]):
            if "amount" not in column_map.values():
                column_map[col] = "amount"
    df = df.rename(columns=column_map)

    if not {"date", "description", "amount"}.issubset(df.columns):
        st.error(f"❌ Could not detect columns. Found: {list(df.columns)}")
        st.info("💡 Download the **Sample CSV** from the sidebar, fill it in, and re-upload!")
        st.stop()
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.strftime("%b %Y")
    df["month_num"] = df["date"].dt.to_period("M")

    # ── Separate credit and debit ─────────────────────────────────────────────
    if "type" in df.columns:
        df_debit = df[df["type"] == "debit"].copy()
        df_credit = df[df["type"] == "credit"].copy()
    else:
        df_debit = df.copy()
        df_credit = pd.DataFrame()

    # Apply month columns to debit df
    df_debit["date"] = pd.to_datetime(df_debit["date"])
    df_debit["month"] = df_debit["date"].dt.strftime("%b %Y")
    df_debit["month_num"] = df_debit["date"].dt.to_period("M")

    # ── Predict Categories on debit only ─────────────────────────────────────
    if "category" not in df_debit.columns:
        df_debit["category"] = model.predict(df_debit["description"])
        st.success("✅ Transactions auto-categorized using ML model!")
    else:
        df_debit = df_debit[df_debit["type"] == "debit"] if "type" in df_debit.columns else df_debit
        st.info("ℹ️ Using existing categories from your file.")

    total_income = df_credit["amount"].sum() if not df_credit.empty else 0
    total_expense = df_debit["amount"].sum()
    total_savings = total_income - total_expense

    # ── KPI Cards ─────────────────────────────────────────────────────────────
    st.markdown("## 📊 Overview")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💰 Total Income", f"₹{total_income:,.0f}")
    col2.metric("💸 Total Expenses", f"₹{total_expense:,.0f}")
    col3.metric("🏦 Savings", f"₹{total_savings:,.0f}", delta=f"{'▲' if total_savings > 0 else '▼'} {abs(total_savings/total_income*100) if total_income > 0 else 0:.1f}%")
    col4.metric("🏷️ Top Expense", df_debit["category"].value_counts().index[0])

    st.markdown("---")

    # ── Charts Row 1 ──────────────────────────────────────────────────────────
    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown("### 🍕 Spending by Category")
        cat_data = df_debit.groupby("category")["amount"].sum().reset_index()
        fig_pie = px.pie(
            cat_data, values="amount", names="category",
            color_discrete_sequence=px.colors.qualitative.Set3,
            hole=0.4
        )
        fig_pie.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_r:
        st.markdown("### 📅 Monthly Spending Trend")
        monthly = df_debit.groupby("month_num")["amount"].sum().reset_index()
        monthly["month_str"] = monthly["month_num"].astype(str)
        fig_line = px.bar(
            monthly, x="month_str", y="amount",
            color="amount",
            color_continuous_scale="Greens",
            labels={"month_str": "Month", "amount": "Amount (₹)"}
        )
        fig_line.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_line, use_container_width=True)

    # ── Charts Row 2 ──────────────────────────────────────────────────────────
    col_l2, col_r2 = st.columns(2)

    with col_l2:
        st.markdown("### 🏷️ Category Breakdown (Bar)")
        fig_bar = px.bar(
            cat_data.sort_values("amount", ascending=True),
            x="amount", y="category", orientation="h",
            color="amount", color_continuous_scale="Blues",
            labels={"amount": "Total Spent (₹)", "category": ""}
        )
        fig_bar.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_r2:
        st.markdown("### 📈 Category Spending Over Time")
        pivot = df_debit.groupby(["month_num", "category"])["amount"].sum().reset_index()
        pivot["month_str"] = pivot["month_num"].astype(str)
        fig_area = px.line(
            pivot, x="month_str", y="amount", color="category",
            labels={"month_str": "Month", "amount": "Amount (₹)"},
            markers=True
        )
        st.plotly_chart(fig_area, use_container_width=True)

    # ── Spending Personality ───────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("## 🧠 Your Spending Personality")

    top_cat = df_debit.groupby("category")["amount"].sum().idxmax()
    total = df_debit["amount"].sum()
    top_pct = df_debit[df_debit["category"] == top_cat]["amount"].sum() / total * 100

    personalities = {
        "Food & Dining": ("🍕 Foodie", "You love eating out! Consider cooking at home 2x a week to save ₹500-1000/month."),
        "Shopping": ("🛍️ Impulse Buyer", "Online shopping is your weakness! Try a 24-hour rule before purchasing."),
        "Entertainment": ("🎬 Entertainment Addict", "You're spending big on subscriptions. Audit them — are you using all of them?"),
        "Transportation": ("🚗 Commuter", "High transport costs! Explore monthly passes or carpooling options."),
        "Bills & Utilities": ("💡 Responsible Spender", "You prioritize essentials. Great foundation — now focus on investing the surplus!"),
        "Education": ("📚 Lifelong Learner", "Investing in yourself is the best ROI. Keep it up!"),
        "Health": ("💪 Health-Conscious", "Great priority! Make sure you also have health insurance coverage."),
        "Transfers & Finance": ("💹 Finance-Savvy", "You're managing money well. Consider diversifying your investments further.")
    }

    name, advice = personalities.get(top_cat, ("💰 Balanced Spender", "You have a balanced spending pattern!"))

    col_p1, col_p2 = st.columns([1, 2])
    with col_p1:
        st.markdown(f"### {name}")
        st.markdown(f"**Top spend: {top_cat}** ({top_pct:.1f}% of total)")
    with col_p2:
        st.info(f"💡 **Insight:** {advice}")

    # ── Smart Nudges ───────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("## 🔔 Smart Nudges")

    nudges = []

    # Nudge 1: High food spending
    food_spend = df_debit[df_debit["category"] == "Food & Dining"]["amount"].sum()
    if food_spend / total_expense > 0.25:
        nudges.append(f"🍕 You're spending **{food_spend/total_expense*100:.0f}%** on Food & Dining. Try meal prepping to cut this by 20%!")

    # Nudge 2: Subscription check
    ent_spend = df_debit[df_debit["category"] == "Entertainment"]["amount"].sum()
    if ent_spend > 500:
        nudges.append(f"📺 ₹{ent_spend:,.0f} on Entertainment! Check if you're using all your subscriptions.")

    # Nudge 3: Increasing trend
    if len(df_debit["month_num"].unique()) >= 2:
        monthly_amounts = df_debit.groupby("month_num")["amount"].sum()
        if monthly_amounts.iloc[-1] > monthly_amounts.iloc[-2]:
            diff = monthly_amounts.iloc[-1] - monthly_amounts.iloc[-2]
            nudges.append(f"📈 Your spending increased by ₹{diff:,.0f} last month. Watch your budget!")

    # Nudge 4: Savings suggestion
    if total_income > 0:
        nudges.append(f"💰 Try saving 20% of your income. Based on ₹{total_income:,.0f} income, aim to save ₹{total_income*0.2:,.0f}/month.")
    else:
        nudges.append(f"💰 Try saving 20% of your income. Based on your spending, aim to save ₹{total_expense*0.2/df_debit['month_num'].nunique():,.0f}/month.")

    for nudge in nudges:
        st.warning(nudge)

    st.markdown("---")
    st.markdown("## 📋 Transaction Details")

    # Show full dataframe with type column if available
    display_df = df.sort_values("date", ascending=False).reset_index(drop=True)
    cols_to_show = ["date", "description", "amount", "type", "category"] if "type" in display_df.columns else ["date", "description", "amount", "category"]
    # Fill category for credit rows
    if "category" not in display_df.columns:
        display_df["category"] = ""
    display_df.loc[display_df.get("type", "debit") == "credit", "category"] = display_df.loc[display_df.get("type", "debit") == "credit", "category"].fillna("Income")
    st.dataframe(display_df[cols_to_show], use_container_width=True)

    # ── Download ───────────────────────────────────────────────────────────────
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download Categorized CSV", csv, "categorized_transactions.csv", "text/csv")

else:
    # ── Landing State ─────────────────────────────────────────────────────────
    st.markdown("""
    <div style='text-align:center; padding: 60px;'>
        <h2>👈 Upload your transactions to get started</h2>
        <p style='color:gray; font-size:18px;'>Or click <b>"Use Demo Data"</b> in the sidebar to see it in action</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🚀 What FinSense does:")
    col1, col2, col3 = st.columns(3)
    col1.success("🤖 **ML Auto-Categorization**\nAutomatically tags every transaction using NLP")
    col2.info("📊 **Visual Dashboard**\nBeautiful charts showing where your money goes")
    col3.warning("🔔 **Smart Nudges**\nPersonalized tips to improve your spending habits")