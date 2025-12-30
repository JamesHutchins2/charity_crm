import streamlit as st
from src.data_loader import load_data, get_main_list_data
from src.views.main_list import render_main_list
from src.views.detail_view import render_detail_view

# Page Config
st.set_page_config(
    page_title="Charity Lead CRM",
    page_icon="📊",
    layout="wide"
)

# Load Data
with st.spinner("Loading Charity Data..."):
    ident_df, fin_df, dir_df, url_df, fin_map = load_data()

# Router
# Check for BN in query params to determine view
query_params = st.query_params
bn_param = query_params.get("bn", None)

if bn_param:
    # Render Detail View
    render_detail_view(bn_param, ident_df, fin_df, dir_df, url_df, fin_map)
else:
    # Render Main List View
    # Prepare merged data for list view
    merged_df = get_main_list_data(ident_df, fin_df, url_df)
    render_main_list(merged_df)
