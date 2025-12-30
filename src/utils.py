import streamlit as st

# Format currency
def format_currency(value):
    if value is None:
        return "$0"
    return f"${value:,.0f}"

# Format large numbers
def format_large_number(value):
    if value >= 1_000_000_000:
        return f"${value/1_000_000_000:.1f}B"
    elif value >= 1_000_000:
        return f"${value/1_000_000:.1f}M"
    elif value >= 1_000:
        return f"${value/1_000:.1f}K"
    return f"${value:.0f}"
