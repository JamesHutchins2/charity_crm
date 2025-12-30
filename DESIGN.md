# Charity Lead Dashboard - Design Document

## 1. Overview
This dashboard is designed for financial advisors to identify potential charity leads. It provides a high-level search and filter interface, along with detailed financial and director information for individual charities.

## 2. Data Sources
- **Identification**: `ident_2023_update.csv` (Names, Addresses, Categories)
- **Financials**: `financial_d_and_schedule_6_2023_updated.csv` (Revenue, Assets, Liabilities)
- **Directors**: `directors.csv` (Board members, positions)
- **Websites**: `weburl_2023_0721.csv` (Charity URLs)
- **Mappings**: `financial_d_map.json` (Column descriptions)

## 3. Page Structure

### 3.1. General List Page (Home)
**Purpose**: To filter and browse the charity dataset to find high-value leads.

**Layout**:
- **Sidebar Filters**:
    - **Search**: Text input for Charity Name or City.
    - **Location**:
        - Province (Dropdown)
        - City (Text/Dropdown)
    - **Financial Filters (Range Sliders & Min/Max)**:
        - Total Revenue (Line 4700)
        - Total Assets (Line 4200)
        - Long-term Investments (Line 4140)
        - Total Expenditures (Line 5100)
- **Top Summary Bar (Key Metrics)**:
    - Displayed at the top of the page, updating dynamically based on active filters.
    - **Total Charities**: Count of charities in current view.
    - **Total Market Assets**: Sum of Total Assets (Line 4200) for current view.
    - **Avg Revenue**: Average Total Revenue (Line 4700), excluding 0s.
    - **Avg Assets**: Average Total Assets (Line 4200), excluding 0s.
    - **Avg Long-term Inv.**: Average Long-term Investments (Line 4140), excluding 0s.
    - **Avg Donations**: Average Receipted Gifts (Line 4500), excluding 0s.
- **Main Content**:
    - **Data Table**:
        - Columns: `BN`, `Legal Name`, `City`, `Province`, `Total Revenue`, `Total Assets`, `Long-term Investments`, `Total Expenditures`.
        - **Sorting**: Interactive sorting (Asc/Desc) for all numeric columns.
        - **Interaction**: Clicking a row navigates to the Lead Detail Page.

### 3.2. Lead Detail Page
**Purpose**: To provide a deep dive into a specific charity's operations, leadership, and digital presence.

**Layout**:
- **Header**:
    - Charity Name (Large Title)
    - **Website Link**: Button/Icon linking to the URL from `weburl_2023_0721.csv` (if available).
    - BN, Address, City, Province, Postal Code.
    - Category/Sub-Category.

- **Section 1: Directors & Network**:
    - **Feature**: **Director Cross-Reference**.
    - Table listing all directors.
    - **Cross-Link Flag**: If a director's name appears in other charities, display a "Network" icon/flag.
    - **Interaction**: Clicking the flag opens a modal or tooltip showing the other charities this director is associated with (Role, Charity Name).

- **Section 2: Financial Overview (Visuals)**:
    - **Key Metrics Cards**: 
        - Total Revenue
        - Total Assets
        - **Long-term Investments** (Highlighted)
        - Total Expenditures
    - **Charts**:
        - *Revenue Composition*: Pie chart.
        - *Expense Allocation*: Bar chart.

- **Section 3: Detailed Financial Statements**:
    - Grouped into collapsible sections:
        - **Assets** (Codes 4100-4250)
        - **Liabilities** (Codes 4300-4350)
        - **Revenue** (Codes 4500-4700)
        - **Expenditures** (Codes 4800-5100)
    - **Format**:
        - Table with `Line Code`, `Description` (from Map), and `Value`.
        - Tooltips: Hovering over a description shows the full definition from the map file.

## 4. Technical Implementation
- **Framework**: Streamlit
- **Data Handling**: Pandas for CSV processing.
- **Navigation**: `st.query_params` or `st.session_state` to handle page routing.
- **Styling**: Custom CSS for a modern, clean look (consistent with financial tools).

## 5. Questions for Review
1. Are there specific financial ratios (e.g., Fundraising Efficiency) you would like calculated and displayed?
2. Should we filter out charities with 0 revenue/assets by default?
3. Are there specific "Red Flags" you want highlighted (e.g., high management costs)?
