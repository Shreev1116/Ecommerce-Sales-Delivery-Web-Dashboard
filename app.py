import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration (Sets browser tab title and wide dashboard layout)
st.set_page_config(page_title="E-Commerce Sales & Delivery Analytics", page_icon="📦", layout="wide")

# 2. Load Cleaned Data (Cached so the website runs super fast)
@st.cache_data
def load_data():
    return pd.read_csv("cleaned_superstore.csv")

df = load_data()

# 3. Website Header
st.title("📦 E-Commerce Sales & Delivery Analytics Dashboard")
st.markdown("Interactive web application tracking **revenue, profit margins, and shipping delivery speeds** across regions and product categories.")

# 4. Interactive Sidebar Filters
st.sidebar.header("🔍 Filter Dashboard")
selected_region = st.sidebar.multiselect(
    "Select Region:",
    options=df["Region"].unique(),
    default=df["Region"].unique()
)

selected_category = st.sidebar.multiselect(
    "Select Product Category:",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)

selected_ship = st.sidebar.multiselect(
    "Select Shipping Mode:",
    options=df["Ship Mode"].unique(),
    default=df["Ship Mode"].unique()
)

# Apply Filters to Dataset
filtered_df = df[
    (df["Region"].isin(selected_region)) &
    (df["Category"].isin(selected_category)) &
    (df["Ship Mode"].isin(selected_ship))
]

# 5. Top Row: 4 Executive KPI Cards
st.subheader("📊 Key Performance Indicators")
col1, col2, col3, col4 = st.columns(4)

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
avg_margin = filtered_df["Profit_Margin_Pct"].mean()
avg_delivery = filtered_df["Delivery_Days"].mean()

col1.metric("Total Revenue", f"${total_sales:,.0f}")
col2.metric("Total Profit", f"${total_profit:,.0f}")
col3.metric("Avg Profit Margin", f"{avg_margin:.1f}%")
col4.metric("Avg Delivery Speed", f"{avg_delivery:.1f} Days")

st.divider()

# 6. Middle Row: 2 Interactive Plotly Charts
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("🚚 Average Delivery Days by Shipping Mode")
    ship_df = filtered_df.groupby("Ship Mode", as_index=False)["Delivery_Days"].mean().sort_values("Delivery_Days")
    fig_ship = px.bar(
        ship_df, x="Ship Mode", y="Delivery_Days", text_auto=".1f",
        color="Delivery_Days", color_continuous_scale="Blues"
    )
    st.plotly_chart(fig_ship, use_container_width=True)

with right_col:
    st.subheader("💰 Sales & Profit by Sub-Category")
    sub_df = filtered_df.groupby("Sub-Category", as_index=False)[["Sales", "Profit"]].sum().sort_values("Sales", ascending=True)
    fig_sub = px.bar(
        sub_df, x="Profit", y="Sub-Category", orientation="h",
        color="Profit", color_continuous_scale="RdYlGn"
    )
    st.plotly_chart(fig_sub, use_container_width=True)

# 7. Bottom Row: Monthly Revenue Trend & Raw Data Explorer
st.subheader("📈 Monthly Revenue Trend")
trend_df = filtered_df.groupby("Order_Month", as_index=False)["Sales"].sum().sort_values("Order_Month")
fig_trend = px.line(trend_df, x="Order_Month", y="Sales", markers=True)
st.plotly_chart(fig_trend, use_container_width=True)

with st.expander("📋 View Filtered Order Data Table"):
    st.dataframe(filtered_df[["Order ID", "Order Date", "Region", "Category", "Sub-Category", "Ship Mode", "Delivery_Days", "Sales", "Profit"]].head(100))
