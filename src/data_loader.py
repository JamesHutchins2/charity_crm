import pandas as pd
import streamlit as st
import json
import os

# Cache the data loading to improve performance
@st.cache_data
def load_data():
    # Define paths
    base_path = "data/raw"
    map_path = "data/maps/financial_d_map.json"
    
    # Load Identification Data
    ident_df = pd.read_csv(os.path.join(base_path, "ident_2023_update.csv"), dtype=str)
    
    # Load Financial Data
    # We only need specific columns for the main view, but loading all for detail view
    fin_df = pd.read_csv(os.path.join(base_path, "financial_d_and_schedule_6_2023_updated.csv"), low_memory=False)
    
    # Load Directors Data
    dir_df = pd.read_csv(os.path.join(base_path, "directors.csv"), dtype=str)
    
    # Load Web URLs
    url_df = pd.read_csv(os.path.join(base_path, "weburl_2023_0721.csv"), dtype=str)
    # Rename BN/NE to BN for consistency across the app
    if 'BN/NE' in url_df.columns:
        url_df = url_df.rename(columns={'BN/NE': 'BN'})
    
    # Load Map
    with open(map_path, 'r') as f:
        fin_map = json.load(f)
        
    return ident_df, fin_df, dir_df, url_df, fin_map

# Helper to merge main list data
@st.cache_data
def get_main_list_data(ident_df, fin_df, url_df):
    # Select key columns from financial data to keep memory usage down for the main merge
    # 4700: Total Revenue, 4200: Total Assets, 4140: Long-term Inv, 5100: Total Exp, 4500: Receipted Gifts
    # 4100: Cash, bank accounts and short-term investments
    fin_cols = ['BN', '4700', '4200', '4140', '5100', '4500', '4100']
    
    # Ensure numeric columns are actually numeric
    for col in fin_cols[1:]:
        if col in fin_df.columns:
            fin_df[col] = pd.to_numeric(fin_df[col], errors='coerce').fillna(0)
            
    # Merge Ident and Financial
    merged = pd.merge(ident_df, fin_df[fin_cols], on='BN', how='left')
    
    # Merge URL
    merged = pd.merge(merged, url_df[['BN', 'Contact URL']], on='BN', how='left')
    
    return merged
