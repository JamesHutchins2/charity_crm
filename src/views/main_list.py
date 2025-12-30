import streamlit as st
import pandas as pd
from src.components import render_top_summary_bar
from src.utils import format_currency

def render_main_list(merged_df):
    st.title("Charity Lead Dashboard")
    
    # Sidebar Filters
    st.sidebar.header("Filters")
    
    # Text Search
    search_term = st.sidebar.text_input("Search Name or City")
    
    # Province Filter
    provinces = sorted(merged_df['Province'].dropna().unique())
    selected_province = st.sidebar.selectbox("Province", ["All"] + provinces)
    
    # City Filter (Dynamic based on province)
    if selected_province != "All":
        cities = sorted(merged_df[merged_df['Province'] == selected_province]['City'].dropna().unique())
    else:
        cities = sorted(merged_df['City'].dropna().unique())
    selected_city = st.sidebar.selectbox("City", ["All"] + cities)
    
    # Category Filter
    categories = sorted(merged_df['Category'].dropna().unique())
    selected_category = st.sidebar.selectbox("Category", ["All"] + categories)
    
    # Financial Filters
    st.sidebar.subheader("Financial Ranges")
    
    # Helper for explicit range inputs
    def get_range_input(label, col):
        # Cast to int to avoid Streamlit type warning with format="%d"
        min_data = int(float(merged_df[col].min()))
        max_data = int(float(merged_df[col].max()))
        
        st.sidebar.markdown(f"**{label}**")
        c1, c2 = st.sidebar.columns(2)
        
        # Min Input
        val_min = c1.number_input(
            "Min", 
            min_value=min_data, # Allow negative values based on data
            max_value=max_data,
            value=min_data,
            step=10000,
            format="%d",
            key=f"{col}_min"
        )
        
        # Max Input
        val_max = c2.number_input(
            "Max", 
            min_value=min_data, # Allow negative values based on data
            max_value=max_data, 
            value=max_data,
            step=10000,
            format="%d",
            key=f"{col}_max"
        )
        
        return val_min, val_max
        
    rev_range = get_range_input("Total Revenue", '4700')
    asset_range = get_range_input("Total Assets", '4200')
    cash_range = get_range_input("Cash & Short-term", '4100')
    
    # Apply Filters
    filtered_df = merged_df.copy()
    
    if search_term:
        filtered_df = filtered_df[
            filtered_df['Legal Name'].str.contains(search_term, case=False, na=False) | 
            filtered_df['City'].str.contains(search_term, case=False, na=False)
        ]
        
    if selected_province != "All":
        filtered_df = filtered_df[filtered_df['Province'] == selected_province]
        
    if selected_city != "All":
        filtered_df = filtered_df[filtered_df['City'] == selected_city]
        
    if selected_category != "All":
        filtered_df = filtered_df[filtered_df['Category'] == selected_category]
        
    filtered_df = filtered_df[
        (filtered_df['4700'] >= rev_range[0]) & (filtered_df['4700'] <= rev_range[1]) &
        (filtered_df['4200'] >= asset_range[0]) & (filtered_df['4200'] <= asset_range[1]) &
        (filtered_df['4100'] >= cash_range[0]) & (filtered_df['4100'] <= cash_range[1])
    ]
    
    # Render Top Summary Bar
    render_top_summary_bar(filtered_df)
    
    # Display Data Table
    # Rename columns for display
    display_cols = {
        'BN': 'BN',
        'Legal Name': 'Charity Name',
        'City': 'City',
        'Province': 'Prov',
        '4700': 'Total Revenue',
        '4200': 'Total Assets',
        '4100': 'Cash & Short-term Inv',
        '4140': 'Long-term Inv',
        '5100': 'Total Exp'
    }
    
    # Configure dataframe for display
    # We reset index to ensure the row selection index matches our dataframe iloc
    display_df = filtered_df[display_cols.keys()].rename(columns=display_cols).reset_index(drop=True)
    
    event = st.dataframe(
        display_df,
        column_config={
            "Total Revenue": st.column_config.NumberColumn(format="$%d"),
            "Total Assets": st.column_config.NumberColumn(format="$%d"),
            "Cash & Short-term Inv": st.column_config.NumberColumn(format="$%d"),
            "Long-term Inv": st.column_config.NumberColumn(format="$%d"),
            "Total Exp": st.column_config.NumberColumn(format="$%d"),
        },
        use_container_width=True,
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row"
    )
    
    # Handle Selection with Button
    selected_bn = None
    selected_name = None
    
    if len(event.selection.rows) > 0:
        selected_index = event.selection.rows[0]
        selected_row = display_df.iloc[selected_index]
        selected_bn = selected_row['BN']
        selected_name = selected_row['Charity Name']

    # Bottom Action Bar
    st.divider()
    col1, col2 = st.columns([3, 1])
    
    with col1:
        if selected_name:
            st.markdown(f"### Selected: **{selected_name}**")
            st.caption(f"BN: {selected_bn}")
        else:
            st.markdown("### Select a charity from the list above")
            st.caption("Click on a row to enable the dashboard view.")
            
    with col2:
        # Button is disabled if no selection
        if st.button("View Dashboard ➔", disabled=(selected_bn is None), type="primary", use_container_width=True):
            if selected_bn:
                st.query_params["bn"] = selected_bn
                st.rerun()
