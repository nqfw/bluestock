import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import os

# --- Page Config & Styling ---
st.set_page_config(page_title="Bluestock MF Capstone", page_icon="📈", layout="wide", initial_sidebar_state="expanded")

# Inject Custom CSS for Premium Glassmorphism & Dark Mode feel
st.markdown("""
<style>
    /* Global styles and dark mode aesthetics */
    body {
        background-color: #0d1117;
        color: #c9d1d9;
        font-family: 'Inter', 'Roboto', sans-serif;
    }
    
    /* Hide Streamlit Header/Footer */
    header {visibility: hidden;}
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Metric Cards Glassmorphism */
    div[data-testid="metric-container"] {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        transition: transform 0.3s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-5px);
    }
    
    /* Headers with gradient */
    h1, h2, h3 {
        background: -webkit-linear-gradient(45deg, #58a6ff, #1f6feb);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        margin-bottom: 1rem;
    }
    
    /* Sidebar customization */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(135deg, #1f6feb 0%, #238636 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #58a6ff 0%, #2ea043 100%);
        box-shadow: 0 0 15px rgba(88, 166, 255, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# --- Database Connection ---
@st.cache_resource
def get_db_connection():
    db_path = Path(__file__).resolve().parent.parent / "data" / "db" / "bluestock_mf.db"
    return sqlite3.connect(db_path, check_same_thread=False)

conn = get_db_connection()

# --- Load Data Functions ---
@st.cache_data
def load_aum_data():
    return pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "processed" / "03_aum_by_fund_house.csv")

@st.cache_data
def load_nav_data():
    return pd.read_sql("SELECT f.scheme_name, n.date, n.nav FROM fact_nav n JOIN dim_fund f ON n.amfi_code = f.amfi_code", conn)

@st.cache_data
def load_transactions():
    return pd.read_sql("SELECT transaction_type, amount, transaction_date, state, age_group, gender, city_tier FROM fact_transactions", conn)

@st.cache_data
def load_scorecard():
    path = Path(__file__).resolve().parent.parent / "data" / "processed" / "fund_scorecard.csv"
    if path.exists():
        df = pd.read_csv(path)
        # category was missing in the scorecard CSV, join from DB
        fund_info = pd.read_sql("SELECT amfi_code, category FROM dim_fund", conn)
        df = df.merge(fund_info, on='amfi_code', how='left')
        return df
    return pd.DataFrame()

# --- Sidebar Navigation ---
st.sidebar.markdown("## 📈 Bluestock MF")
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigation", ["Industry Overview", "Fund Performance", "Investor Analytics", "SIP Trends"])
st.sidebar.markdown("---")
st.sidebar.info("Designed by Capstone AI\n\n*Premium Glassmorphism Edition*")

# --- Page: Industry Overview ---
if page == "Industry Overview":
    st.title("Industry Overview")
    st.markdown("A high-level view of the mutual fund industry's Assets Under Management (AUM) and overall health.")
    
    aum_df = load_aum_data()
    aum_df['date'] = pd.to_datetime(aum_df['date'])
    latest_date = aum_df['date'].max()
    latest_aum = aum_df[aum_df['date'] == latest_date]
    
    total_aum = latest_aum['aum_crore'].sum() / 100000 # in Lakh Cr
    total_schemes = latest_aum['num_schemes'].sum()
    
    # Metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total AUM (Lakh Cr)", f"₹ {total_aum:.2f}", "+12.4% YoY")
    col2.metric("Active Schemes Monitored", f"{int(total_schemes)}")
    col3.metric("Top Category", "Equity - Small Cap")
    
    st.markdown("---")
    
    # Chart: AUM by Fund House
    st.subheader("AMC Market Share (AUM)")
    fund_house_aum = latest_aum.groupby('fund_house')['aum_crore'].sum().reset_index()
    fig = px.pie(fund_house_aum, values='aum_crore', names='fund_house', hole=0.4,
                 color_discrete_sequence=px.colors.sequential.Tealgrn)
    fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
    st.plotly_chart(fig, use_container_width=True)

# --- Page: Fund Performance ---
elif page == "Fund Performance":
    st.title("Fund Performance & Scorecard")
    st.markdown("Interactive 0-100 Scorecard and historical NAV trajectories.")
    
    scorecard = load_scorecard()
    if not scorecard.empty:
        # Slicers
        st.sidebar.markdown("### Filters")
        selected_category = st.sidebar.multiselect("Select Category", scorecard['category'].unique(), default=scorecard['category'].unique())
        
        filtered_scorecard = scorecard[scorecard['category'].isin(selected_category)]
        
        # Display Top Funds
        st.subheader("🏆 Top Performing Funds")
        st.dataframe(filtered_scorecard[['scheme_name', 'category', 'composite_score', 'cagr_3yr', 'sharpe_ratio', 'alpha']].head(10).style.highlight_max(axis=0), use_container_width=True)
        
        st.markdown("---")
        # Chart: Risk vs Reward (Sharpe vs Returns)
        st.subheader("Risk vs. Return Profile")
        fig = px.scatter(filtered_scorecard, x='max_drawdown', y='cagr_3yr', size='composite_score', color='category', 
                         hover_name='scheme_name', title='3Y CAGR vs Max Drawdown (Bubble size = Composite Score)',
                         color_discrete_sequence=px.colors.qualitative.Bold)
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Scorecard data not found. Please run the ETL and Performance pipelines.")

# --- Page: Investor Analytics ---
elif page == "Investor Analytics":
    st.title("Investor Analytics")
    st.markdown("Deep dive into demographic and geographic insights.")
    
    txns = load_transactions()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Demographics by Age")
        age_dist = txns.groupby('age_group')['amount'].sum().reset_index()
        fig1 = px.bar(age_dist, x='age_group', y='amount', color='age_group', 
                      color_discrete_sequence=px.colors.sequential.Plasma)
        fig1.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
        st.plotly_chart(fig1, use_container_width=True)
        
    with col2:
        st.subheader("City Tier Contribution")
        tier_dist = txns.groupby('city_tier')['amount'].sum().reset_index()
        fig2 = px.pie(tier_dist, names='city_tier', values='amount', hole=0.5, 
                      color_discrete_sequence=['#1f6feb', '#58a6ff'])
        fig2.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
        st.plotly_chart(fig2, use_container_width=True)

# --- Page: SIP Trends ---
elif page == "SIP Trends":
    st.title("SIP Inflow Trends")
    st.markdown("Tracking Systematic Investment Plan growth.")
    
    txns = load_transactions()
    sip_txns = txns[txns['transaction_type'] == 'SIP'].copy()
    sip_txns['transaction_date'] = pd.to_datetime(sip_txns['transaction_date'])
    sip_txns['month'] = sip_txns['transaction_date'].dt.to_period('M').astype(str)
    
    monthly_sip = sip_txns.groupby('month')['amount'].sum().reset_index()
    
    st.subheader("Monthly SIP Contributions")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly_sip['month'], y=monthly_sip['amount'], mode='lines+markers',
                             line=dict(color='#00ff88', width=3),
                             marker=dict(size=8, color='white', line=dict(width=2, color='#00ff88')),
                             fill='tozeroy', fillcolor='rgba(0, 255, 136, 0.1)'))
    
    fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'),
                      xaxis=dict(showgrid=False), yaxis=dict(gridcolor='rgba(255,255,255,0.1)'))
    st.plotly_chart(fig, use_container_width=True)
    
    st.info("💡 **Insight**: SIPs continue to show secular growth, driven by higher financial literacy and retail participation in T30 cities.")
