import streamlit as st
import pandas as pd
import plotly.express as px
from src.utils import format_currency

def render_detail_view(bn, ident_df, fin_df, dir_df, url_df, fin_map):
    # Back button
    if st.button("← Back to List"):
        st.query_params.clear()
        st.rerun()
        
    # Get specific charity data
    charity_ident = ident_df[ident_df['BN'] == bn].iloc[0]
    charity_fin = fin_df[fin_df['BN'] == bn].iloc[0]
    charity_dirs = dir_df[dir_df['BN'] == bn]
    charity_url = url_df[url_df['BN'] == bn]
    
    # Header
    st.title(charity_ident['Legal Name'])
    
    # Website Link
    if not charity_url.empty:
        url = charity_url.iloc[0]['Contact URL']
        if url:
            if not url.startswith('http'):
                url = 'http://' + url
            st.markdown(f"[🌐 Visit Website]({url})")
            
    # Basic Info
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**BN:** {bn}")
        st.write(f"**Address:** {charity_ident.get('Address Line 1', '')}, {charity_ident.get('City', '')}, {charity_ident.get('Province', '')}")
    with col2:
        st.write(f"**Category:** {charity_ident.get('Category', '')}")
        st.write(f"**Sub-Category:** {charity_ident.get('Sub Category', '')}")
        
    st.divider()
    
    # Section 1: Directors & Network
    st.header("Directors & Network")
    
    # Check for network connections (directors on other boards)
    # This is computationally expensive, so we do it only for displayed directors
    
    director_data = []
    for _, row in charity_dirs.iterrows():
        # Find other charities this director is part of
        # Matching on First Name + Last Name (Simple heuristic)
        d_name_first = row['First Name']
        d_name_last = row['Last Name']
        
        # Filter all directors for this name
        matches = dir_df[
            (dir_df['First Name'] == d_name_first) & 
            (dir_df['Last Name'] == d_name_last) & 
            (dir_df['BN'] != bn)
        ]
        
        network_count = len(matches)
        network_flag = "🚩" if network_count > 0 else ""
        
        director_data.append({
            "First Name": d_name_first,
            "Last Name": d_name_last,
            "Position": row['Position'],
            "Network": network_flag,
            "Other Boards": network_count
        })
        
    st.dataframe(pd.DataFrame(director_data), use_container_width=True, hide_index=True)
    
    if any(d['Other Boards'] > 0 for d in director_data):
        st.caption("🚩 indicates this director serves on other charity boards.")
        
    st.divider()
    
    # Section 2: Financial Overview
    st.header("Financial Overview")
    
    # Key Metrics
    m1, m2, m3, m4 = st.columns(4)
    
    # Helper to safely get float
    def get_val(code):
        val = charity_fin.get(code, 0)
        return float(val) if pd.notnull(val) else 0
        
    rev = get_val('4700')
    assets = get_val('4200')
    lt_inv = get_val('4140')
    exp = get_val('5100')
    
    m1.metric("Total Revenue", format_currency(rev))
    m2.metric("Total Assets", format_currency(assets))
    m3.metric("Long-term Inv.", format_currency(lt_inv))
    m4.metric("Total Expenditures", format_currency(exp))
    
    # Charts
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Revenue Composition")
        # 4500: Receipted Gifts, 4570: Gov Revenue, 4630: Fundraising, 4580: Investment Income
        rev_data = {
            "Donations": get_val('4500'),
            "Government": get_val('4570'),
            "Fundraising": get_val('4630'),
            "Investments": get_val('4580'),
            "Other": rev - (get_val('4500') + get_val('4570') + get_val('4630') + get_val('4580'))
        }
        # Filter out zero or negative values for pie chart
        rev_df = pd.DataFrame([{'Source': k, 'Value': v} for k, v in rev_data.items() if v > 0])
        if not rev_df.empty:
            fig_rev = px.pie(rev_df, values='Value', names='Source', hole=0.4)
            st.plotly_chart(fig_rev, use_container_width=True)
        else:
            st.write("No revenue data available for chart.")
            
    with c2:
        st.subheader("Expense Allocation")
        # 5000: Charitable, 5010: Management, 5020: Fundraising
        exp_data = {
            "Charitable": get_val('5000'),
            "Management": get_val('5010'),
            "Fundraising": get_val('5020')
        }
        exp_df = pd.DataFrame([{'Type': k, 'Value': v} for k, v in exp_data.items() if v > 0])
        if not exp_df.empty:
            fig_exp = px.bar(exp_df, x='Type', y='Value')
            st.plotly_chart(fig_exp, use_container_width=True)
        else:
            st.write("No expense data available for chart.")
            
    st.divider()
    
    # Section 3: Detailed Financial Statements
    st.header("Detailed Financial Statements")
    
    def render_financial_section(title, codes):
        st.subheader(title)
        data = []
        for code in codes:
            if code in charity_fin and pd.notnull(charity_fin[code]):
                val = float(charity_fin[code])
                if val != 0: # Only show non-zero lines
                    map_info = fin_map.get(code, {})
                    data.append({
                        "Code": code,
                        "Description": map_info.get('title', 'Unknown'),
                        "Value": format_currency(val),
                        "Definition": map_info.get('description', '')
                    })
        
        if data:
            st.dataframe(
                pd.DataFrame(data), 
                column_config={
                    "Definition": st.column_config.TextColumn("Definition", help="Hover for details")
                },
                use_container_width=True,
                hide_index=True
            )
        else:
            st.caption("No data available for this section.")
        st.divider()

    # Define sections based on map codes
    # Assets: 4100-4250
    # Ensure 4100 (Cash) and 4140 (Investments) are included
    asset_codes = [str(c) for c in [4100, 4110, 4120, 4130, 4140, 4150, 4155, 4160, 4165, 4166, 4170, 4200, 4250]]
    render_financial_section("Assets", asset_codes)
    
    # Liabilities: 4300-4350
    liab_codes = [str(c) for c in [4300, 4310, 4320, 4330, 4350]]
    render_financial_section("Liabilities", liab_codes)
    
    # Revenue: 4500-4700
    rev_codes = [str(c) for c in [4500, 4510, 4530, 4540, 4550, 4560, 4570, 4571, 4575, 4580, 4600, 4610, 4620, 4630, 4640, 4650, 4700]]
    render_financial_section("Revenue", rev_codes)
    
    # Expenditures: 4800-5100
    exp_codes = [str(c) for c in [4800, 4810, 4820, 4830, 4840, 4850, 4860, 4870, 4880, 4890, 4900, 4920, 4950, 5000, 5010, 5020, 5040, 5050, 5100]]
    render_financial_section("Expenditures", exp_codes)
