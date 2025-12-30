import streamlit as st
from src.utils import format_large_number, format_currency

def render_top_summary_bar(df):
    # Calculate metrics
    total_charities = len(df)
    
    # Filter out zeros for averages
    assets_no_zero = df[df['4200'] > 0]['4200']
    rev_no_zero = df[df['4700'] > 0]['4700']
    inv_no_zero = df[df['4140'] > 0]['4140']
    don_no_zero = df[df['4500'] > 0]['4500']
    
    total_assets = df['4200'].sum()
    avg_assets = assets_no_zero.mean() if not assets_no_zero.empty else 0
    avg_rev = rev_no_zero.mean() if not rev_no_zero.empty else 0
    avg_inv = inv_no_zero.mean() if not inv_no_zero.empty else 0
    avg_don = don_no_zero.mean() if not don_no_zero.empty else 0
    
    # Display metrics in columns
    st.markdown("### Market Overview")
    cols = st.columns(6)
    
    with cols[0]:
        st.metric("Total Charities", f"{total_charities:,}")
    with cols[1]:
        st.metric("Total Market Assets", format_large_number(total_assets))
    with cols[2]:
        st.metric("Avg Revenue", format_large_number(avg_rev))
    with cols[3]:
        st.metric("Avg Assets", format_large_number(avg_assets))
    with cols[4]:
        st.metric("Avg LT Inv.", format_large_number(avg_inv))
    with cols[5]:
        st.metric("Avg Donations", format_large_number(avg_don))
    
    st.divider()
