
import streamlit as st
import pandas as pd
import plotly.express as px

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="MarketEdge Analytics",
    page_icon="📊",
    layout="wide"
)

# ----------------------------------
# CUSTOM DESIGN
# ----------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #101820;
        color: #F4F7FA;
    }

    [data-testid="stSidebar"] {
        background-color: #17232D;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] p {
        color: white;
    }

    div[data-testid="stMetric"] {
        background-color: #1C2B36;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #304451;
    }

    div[data-testid="stMetricLabel"] {
        color: #A9BAC6;
    }

    div[data-testid="stMetricValue"] {
        color: #55D6A4;
    }

    h1, h2, h3 {
        color: #55D6A4 !important;
    }

    hr {
        border-color: #304451;
    }
</style>
""", unsafe_allow_html=True)


# ----------------------------------
# LOAD DATA
# ----------------------------------

@st.cache_data
def load_data():
    campaigns = pd.read_csv("data/MarketEdge_Campaigns.csv")
    channels = pd.read_csv("data/MarketEdge_Channels.csv")
    contacts = pd.read_csv("data/MarketEdge_ContactEvents.csv")
    customers = pd.read_csv("data/MarketEdge_Customers.csv")
    purchases = pd.read_csv("data/MarketEdge_Purchases.csv")

    return campaigns, channels, contacts, customers, purchases


campaigns, channels, contacts, customers, purchases = load_data()


# ----------------------------------
# CALCULATE KPIs
# ----------------------------------

total_campaigns = campaigns["Campaign_ID"].nunique()
total_customers = customers["Customer_ID"].nunique()
total_revenue = purchases["Revenue"].sum()
total_conversions = contacts["Converted"].sum()


# ----------------------------------
# SIDEBAR NAVIGATION
# ----------------------------------

st.sidebar.title("📊 MarketEdge")
st.sidebar.caption("Marketing Analytics Dashboard")

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Business Overview",
        "Campaign Performance",
        "Channel Performance",
        "Marketing Funnel",
        "Campaign Trend",
        "Response Distribution",
        "Cost per Conversion",
        "Dataset Explorer"
    ]
)

st.sidebar.divider()

st.sidebar.caption("MarketEdge Analytics | 2026")


# ----------------------------------
# BUSINESS OVERVIEW
# ----------------------------------

if page == "Business Overview":

    st.title("Business Overview")
    st.caption("Overall marketing campaign performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Campaigns", total_campaigns)
    col2.metric("Total Customers", f"{total_customers:,}")
    col3.metric("Total Revenue", f"₹{total_revenue:,.0f}")
    col4.metric("Total Conversions", f"{total_conversions:,}")

    st.divider()

    st.subheader("Campaign Revenue")

    fig = px.bar(
        campaigns,
        x="Campaign_Name",
        y="Revenue",
        title="Revenue by Campaign",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)


# ----------------------------------
# CAMPAIGN PERFORMANCE
# ----------------------------------

elif page == "Campaign Performance":

    st.title("Campaign Performance")
    st.caption("Compare revenue and purchasing customers")

    st.subheader("Revenue by Campaign")

    fig1 = px.bar(
        campaigns,
        x="Campaign_Name",
        y="Revenue",
        title="Revenue by Campaign",
        template="plotly_dark"
    )

    st.plotly_chart(fig1, use_container_width=True)

    st.divider()

    st.subheader("Unique Purchasing Customers")

    customer_purchase = contacts[
        contacts["Converted"] == 1
    ]

    customer_purchase = customer_purchase.groupby(
        "Campaign_ID"
    )["Customer_ID"].nunique().reset_index()

    fig2 = px.bar(
        customer_purchase,
        x="Campaign_ID",
        y="Customer_ID",
        title="Unique Customers Purchased by Campaign",
        template="plotly_dark"
    )

    st.plotly_chart(fig2, use_container_width=True)


# ----------------------------------
# CHANNEL PERFORMANCE
# ----------------------------------

elif page == "Channel Performance":

    st.title("Channel Performance")
    st.caption("Compare marketing channel performance")

    st.subheader("Purchasing Customers by Channel")

    channel_customers = contacts[
        contacts["Converted"] == 1
    ]

    channel_customers = channel_customers.groupby(
        "Channel_Used"
    )["Customer_ID"].nunique()

    st.bar_chart(channel_customers)

    st.divider()

    st.subheader("Revenue by Channel")

    channel_revenue = purchases.merge(
        channels,
        on="Channel_ID"
    )

    channel_summary = channel_revenue.groupby(
        "Channel_Used"
    )["Revenue"].sum()

    st.bar_chart(channel_summary)


# ----------------------------------
# MARKETING FUNNEL
# ----------------------------------

elif page == "Marketing Funnel":

    st.title("Marketing Funnel")
    st.caption("Customer journey from message to purchase")

    funnel = contacts[[
        "Messages_Sent",
        "Delivered",
        "Opened",
        "Clicked",
        "Lead_Generated",
        "Converted"
    ]].sum()

    st.bar_chart(funnel)

    st.divider()

    st.subheader("Funnel Data")

    st.dataframe(funnel)


# ----------------------------------
# CAMPAIGN TREND
# ----------------------------------

elif page == "Campaign Trend":

    st.title("Campaign Trend")
    st.caption("Campaign revenue over time")

    trend = campaigns.copy()

    trend["Date"] = pd.to_datetime(trend["Date"])

    trend = trend.sort_values("Date")

    fig = px.line(
        trend,
        x="Date",
        y="Revenue",
        title="Campaign Revenue Trend",
        markers=True,
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)


# ----------------------------------
# RESPONSE DISTRIBUTION
# ----------------------------------

elif page == "Response Distribution":

    st.title("Response Distribution")
    st.caption("Converted vs non-converted contacts")

    response = contacts["Converted"].value_counts()

    fig = px.pie(
        values=response.values,
        names=["Converted" if x == 1 else "Not Converted"
               for x in response.index],
        title="Customer Response Distribution",
        hole=0.45,
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)


# ----------------------------------
# COST PER CONVERSION
# ----------------------------------

elif page == "Cost per Conversion":

    st.title("Cost per Conversion")
    st.caption("Campaign spending efficiency")

    cost = campaigns.copy()

    cost["Cost_Per_Conversion"] = (
        cost["Campaign_Spend"] /
        cost["Conversions"].replace(0, float("nan"))
    )

    fig = px.bar(
        cost,
        x="Campaign_Name",
        y="Cost_Per_Conversion",
        title="Cost per Conversion by Campaign",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)


# ----------------------------------
# DATASET EXPLORER
# ----------------------------------

elif page == "Dataset Explorer":

    st.title("Dataset Explorer")
    st.caption("Explore the original project datasets")

    dataset_name = st.selectbox(
        "Select Dataset",
        [
            "Campaigns",
            "Channels",
            "Contacts",
            "Customers",
            "Purchases"
        ]
    )

    dataset = {
        "Campaigns": campaigns,
        "Channels": channels,
        "Contacts": contacts,
        "Customers": customers,
        "Purchases": purchases
    }

    selected_data = dataset[dataset_name]

    st.write("Total Rows:", len(selected_data))
    st.write("Total Columns:", len(selected_data.columns))

    st.dataframe(
        selected_data,
        use_container_width=True
    )

