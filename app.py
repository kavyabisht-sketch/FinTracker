import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="FinTrack | Personal Expense Dashboard",
    page_icon="💳",
    layout="wide"
)

# --- CUSTOM CSS FOR ATTRACTIVE UI ---
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

# --- GENERATE SAMPLE DATA (USING NUMPY & PANDAS) ---
@st.cache_data
def load_initial_data():
    np.random.seed(42)
    num_rows = 60
    categories = ['Food & Dining', 'Rent & Utilities', 'Shopping', 'Transport', 'Entertainment', 'Healthcare']
    weights = [0.30, 0.20, 0.20, 0.15, 0.10, 0.05]
    
    dates = [datetime.today() - timedelta(days=np.random.randint(0, 30)) for _ in range(num_rows)]
    chosen_cats = np.random.choice(categories, size=num_rows, p=weights)
    
    # Generate realistic amounts based on category using NumPy
    amounts = []
    for cat in chosen_cats:
        if cat == 'Rent & Utilities':
            amounts.append(np.round(np.random.uniform(500, 1500), 2))
        elif cat == 'Shopping':
            amounts.append(np.round(np.random.uniform(30, 250), 2))
        elif cat == 'Food & Dining':
            amounts.append(np.round(np.random.uniform(10, 80), 2))
        else:
            amounts.append(np.round(np.random.uniform(15, 120), 2))
            
    df = pd.DataFrame({
        'Date': pd.to_datetime(dates).date,
        'Category': chosen_cats,
        'Amount': amounts,
        'Payment_Mode': np.random.choice(['UPI / Card', 'Cash', 'Net Banking'], size=num_rows)
    })
    return df.sort_values(by='Date', ascending=False).reset_index(drop=True)

# Initialize Session State to store data dynamically
if 'expenses' not in st.session_state:
    st.session_state.expenses = load_initial_data()

# --- SIDEBAR: ADD NEW EXPENSE & FILTERS ---
st.sidebar.header("➕ Add New Expense")
with st.sidebar.form("expense_form", clear_on_submit=True):
    exp_date = st.date_input("Date", datetime.today())
    exp_cat = st.selectbox("Category", ['Food & Dining', 'Rent & Utilities', 'Shopping', 'Transport', 'Entertainment', 'Healthcare'])
    exp_amount = st.number_input("Amount (₹)", min_value=1.0, max_value=100000.0, value=150.0, step=10.0)
    exp_mode = st.radio("Payment Mode", ['UPI / Card', 'Cash', 'Net Banking'], horizontal=True)
    submitted = st.form_submit_button("Add Expense")
    
    if submitted:
        new_row = pd.DataFrame({
            'Date': [exp_date],
            'Category': [exp_cat],
            'Amount': [exp_amount],
            'Payment_Mode': [exp_mode]
        })
        st.session_state.expenses = pd.concat([new_row, st.session_state.expenses], ignore_index=True)
        st.sidebar.success("Expense Added!")

st.sidebar.markdown("---")
st.sidebar.header("🔍 Filter Data")
selected_categories = st.sidebar.multiselect(
    "Select Categories",
    options=st.session_state.expenses['Category'].unique(),
    default=st.session_state.expenses['Category'].unique()
)

# Filter DataFrame
df_filtered = st.session_state.expenses[st.session_state.expenses['Category'].isin(selected_categories)]

# --- MAIN DASHBOARD ---
st.title("💳 Personal Finance & Expense Dashboard")
st.markdown("Track your daily spending, analyze category trends, and monitor your budget in real time.")

# --- KPI METRICS ROW (USING NUMPY) ---
if not df_filtered.empty:
    total_spend = np.sum(df_filtered['Amount'])
    avg_spend = np.mean(df_filtered['Amount'])
    max_spend = np.max(df_filtered['Amount'])
    top_category = df_filtered.groupby('Category')['Amount'].sum().idxmax()
else:
    total_spend = avg_spend = max_spend = 0
    top_category = "N/A"

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Spend", f"₹{total_spend:,.2f}")
col2.metric("Average Transaction", f"₹{avg_spend:,.2f}")
col3.metric("Highest Single Expense", f"₹{max_spend:,.2f}")
col4.metric("Top Spending Category", top_category)

st.markdown("---")

# --- VISUALIZATIONS (MATPLOTLIB) ---
if not df_filtered.empty:
    chart_col1, chart_col2 = st.columns(2)

    # Chart 1: Donut Chart of Spending by Category
    with chart_col1:
        st.subheader("📊 Spending Breakdown by Category")
        cat_data = df_filtered.groupby('Category')['Amount'].sum().sort_values(ascending=False)
        
        fig1, ax1 = plt.subplots(figsize=(6, 4.5))
        colors = plt.cm.Pastel1(np.linspace(0, 1, len(cat_data)))
        wedges, texts, autotexts = ax1.pie(
            cat_data, 
            labels=cat_data.index, 
            autopct='%1.1f%%', 
            startangle=140, 
            colors=colors,
            pctdistance=0.80,
            wedgeprops=dict(width=0.4, edgecolor='white')
        )
        plt.setp(autotexts, size=9, weight="bold", color="#333333")
        plt.setp(texts, size=9)
        ax1.axis('equal')  
        st.pyplot(fig1)

    # Chart 2: Daily Spending Trend Line Chart
    with chart_col2:
        st.subheader("📈 Daily Spending Trend")
        daily_data = df_filtered.groupby('Date')['Amount'].sum().sort_index()
        
        fig2, ax2 = plt.subplots(figsize=(6, 4.5))
        ax2.plot(daily_data.index, daily_data.values, marker='o', color='#4A90E2', linewidth=2, markersize=5)
        ax2.fill_between(daily_data.index, daily_data.values, color='#4A90E2', alpha=0.15)
        
        # Add mean line using NumPy
        mean_val = np.mean(daily_data.values)
        ax2.axhline(mean_val, color='#E74C3C', linestyle='--', linewidth=1.2, label=f'Daily Avg: ₹{mean_val:.0f}')
        
        ax2.set_ylabel("Amount (₹)")
        ax2.grid(True, linestyle=':', alpha=0.6)
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        plt.xticks(rotation=45, fontsize=8)
        ax2.legend()
        st.pyplot(fig2)

    # --- DATA TABLE & CSV EXPORT ---
    st.markdown("---")
    st.subheader("🧾 Recent Transactions")
    st.dataframe(df_filtered, use_container_width=True, height=250)
    
    # Download button
    csv = df_filtered.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data as CSV",
        data=csv,
        file_name='my_expenses.csv',
        mime='text/csv',
    )
else:
    st.warning("No transactions match your filter selection. Please select at least one category in the sidebar.")

# --- FOOTER ---
st.markdown("---")
st.markdown("<p style='text-align: center; color: gray;'>Made by Kavya</p>", unsafe_allow_html=True)