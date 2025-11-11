import streamlit as st
import pandas as pd
from typing import Dict, List, Tuple

# Contract specifications
CONTRACTS = {
    'ES': {'name': 'E-mini S&P 500', 'tick_value': 12.50, 'ticks_per_point': 4},
    'MES': {'name': 'Micro E-mini S&P 500', 'tick_value': 1.25, 'ticks_per_point': 4},
    'NQ': {'name': 'E-mini NASDAQ-100', 'tick_value': 5.00, 'ticks_per_point': 4},
    'MNQ': {'name': 'Micro E-mini NASDAQ-100', 'tick_value': 0.50, 'ticks_per_point': 4},
    'YM': {'name': 'E-mini Dow', 'tick_value': 5.00, 'ticks_per_point': 1},
    'MYM': {'name': 'Micro E-mini Dow', 'tick_value': 0.50, 'ticks_per_point': 1}
}


def get_value_per_point(contract_symbol: str) -> float:
    """Calculate dollar value per point for a contract"""
    contract = CONTRACTS[contract_symbol]
    return contract['tick_value'] * contract['ticks_per_point']


def calculate_covering_queen(
    total_contracts: int,
    stop_loss_points: float,
    contracts_to_close: int,
    value_per_point: float,
    cash_flow: float = 0
) -> Dict[str, float]:
    """
    Method 1: Covering the Queen (TRUE Risk-Free)
    Close X contracts so that profit equals remaining risk
    Points needed = (Remaining_Contracts × Stop_Loss) / Contracts_To_Close
    """
    # Calculate remaining contracts after closing
    remaining_contracts = total_contracts - contracts_to_close

    # Calculate remaining risk in dollars
    remaining_risk = remaining_contracts * stop_loss_points * value_per_point

    # Points needed so profit equals remaining risk
    points_needed = remaining_risk / (contracts_to_close * value_per_point)

    # Add cash flow if specified
    if cash_flow > 0:
        points_with_cashflow = (remaining_risk + cash_flow) / (contracts_to_close * value_per_point)
    else:
        points_with_cashflow = points_needed

    profit_at_target = contracts_to_close * value_per_point * points_with_cashflow

    return {
        'points_base': round(points_needed, 2),
        'points_with_cashflow': round(points_with_cashflow, 2),
        'profit': round(profit_at_target, 2)
    }


def calculate_initial_balance(
    total_contracts: int,
    stop_loss_points: float,
    contracts_to_close: int,
    value_per_point: float,
    cash_flow: float = 0
) -> Dict[str, float]:
    """
    Method 2: Initial Balance Coverage (Full Recovery)
    Close X contracts to recover entire initial dollar risk
    Points needed = Total_Risk_$ / (X × Value_Per_Point)
    """
    # Total dollar risk
    total_risk = total_contracts * stop_loss_points * value_per_point

    # Points needed to recover full dollar amount
    points_needed = total_risk / (contracts_to_close * value_per_point)

    # Add cash flow if specified
    if cash_flow > 0:
        points_with_cashflow = (total_risk + cash_flow) / (contracts_to_close * value_per_point)
    else:
        points_with_cashflow = points_needed

    profit_at_target = contracts_to_close * value_per_point * points_with_cashflow

    return {
        'points_base': round(points_needed, 2),
        'points_with_cashflow': round(points_with_cashflow, 2),
        'profit': round(profit_at_target, 2)
    }


def calculate_contracts_from_risk(risk_dollars: float, stop_loss_points: float, value_per_point: float) -> int:
    """Calculate how many contracts can be traded with given risk"""
    # Contracts = Risk / (Stop_Loss × Value_Per_Point)
    contracts = risk_dollars / (stop_loss_points * value_per_point)
    return int(contracts)  # Round down to whole contracts


def get_row_color(points_needed: float, stop_loss: float) -> str:
    """Determine row color based on difficulty"""
    ratio = points_needed / stop_loss
    if ratio <= 2:
        return 'background-color: #d4edda'  # Green - realistic
    elif ratio <= 4:
        return 'background-color: #fff3cd'  # Yellow - moderate
    else:
        return 'background-color: #f8d7da'  # Red - difficult


def calculate_all_scenarios(
    total_contracts: int,
    stop_loss_points: float,
    value_per_point: float,
    calculation_method: str,
    cash_flow: float = 0
) -> pd.DataFrame:
    """Generate all possible scenarios for closing contracts"""
    scenarios = []

    # Calculate for closing 1 to N-1 contracts (can't close all)
    for contracts_to_close in range(1, total_contracts):
        remaining = total_contracts - contracts_to_close

        if calculation_method == "Covering the Queen":
            calc = calculate_covering_queen(
                total_contracts, stop_loss_points, contracts_to_close,
                value_per_point, cash_flow
            )
        else:  # Initial Balance Coverage
            calc = calculate_initial_balance(
                total_contracts, stop_loss_points, contracts_to_close,
                value_per_point, cash_flow
            )

        scenario = {
            'Contracts to Close': contracts_to_close,
            'Remaining Contracts': remaining,
            'Points Needed': calc['points_base'] if cash_flow == 0 else calc['points_with_cashflow'],
        }

        if cash_flow > 0:
            scenario['Points (No Cash Flow)'] = calc['points_base']
            scenario['Points (With Cash Flow)'] = calc['points_with_cashflow']
            scenario['Total Profit'] = f"${calc['profit']:.2f}"

        scenarios.append(scenario)

    return pd.DataFrame(scenarios)


# Streamlit UI
st.set_page_config(page_title="Covering the Queen Calculator", layout="wide")

# Sidebar
with st.sidebar:
    st.title("📊 Covering the Queen")
    st.markdown("---")

    # Asset Selection
    st.subheader("Asset Selection")
    selected_asset = st.selectbox(
        "Futures Contract",
        options=list(CONTRACTS.keys()),
        index=3,  # Default to MNQ
        format_func=lambda x: f"{x} - {CONTRACTS[x]['name']}"
    )

    contract_info = CONTRACTS[selected_asset]
    value_per_point = get_value_per_point(selected_asset)

    st.info(f"**Tick Value:** ${contract_info['tick_value']:.2f}\n\n"
            f"**Value per Point:** ${value_per_point:.2f}")

    st.markdown("---")

    # Input Mode Selection
    st.subheader("Input Mode")
    input_mode = st.radio(
        "Choose how to configure position:",
        options=["Contracts + Stop Loss", "Dollar Risk + Explore SL"],
        help="Contracts + Stop Loss: Direct position entry\nDollar Risk + Explore SL: See scenarios for different stop loss sizes"
    )

    st.markdown("---")

    # Position Details - Conditional based on input mode
    if input_mode == "Contracts + Stop Loss":
        st.subheader("Position Details")
        total_contracts = st.number_input(
            "Total Contracts",
            min_value=2,
            value=10,
            step=1,
            help="Minimum 2 contracts required"
        )

        stop_loss_points = st.number_input(
            "Stop Loss (Points)",
            min_value=0.01,
            value=6.0,
            step=0.25,
            format="%.2f"
        )

        total_risk = total_contracts * stop_loss_points * value_per_point
        st.metric("Total Risk", f"${total_risk:.2f}")

    else:  # Dollar Risk mode
        st.subheader("Risk Settings")
        risk_amount = st.number_input(
            "Dollar Risk Amount ($)",
            min_value=10.0,
            value=200.0,
            step=10.0,
            format="%.2f"
        )

        st.subheader("Stop Loss Range")
        col1, col2 = st.columns(2)
        with col1:
            min_sl = st.number_input(
                "Min SL (points)",
                min_value=1.0,
                value=5.0,
                step=0.5,
                format="%.1f"
            )
        with col2:
            max_sl = st.number_input(
                "Max SL (points)",
                min_value=min_sl + 1,
                value=20.0,
                step=0.5,
                format="%.1f"
            )

        sl_increment = st.selectbox(
            "Increment",
            options=[2.5, 5.0],
            format_func=lambda x: f"{x:.1f} points"
        )

    st.markdown("---")

    # Calculation Mode
    st.subheader("Calculation Mode")
    calculation_mode = st.radio(
        "Method",
        options=["Covering the Queen", "Initial Balance Coverage", "Both Methods"],
        help="Covering the Queen: Close contracts so profit = remaining risk (TRUE risk-free)\nInitial Balance Coverage: Recover entire initial dollar risk"
    )

    st.markdown("---")

    # Cash Flow
    st.subheader("Cash Flow (Optional)")
    enable_cashflow = st.checkbox("Add Cash Flow Target")
    cash_flow_amount = 0
    if enable_cashflow:
        cash_flow_amount = st.number_input(
            "Cash Flow Amount ($)",
            min_value=0.0,
            value=50.0,
            step=10.0
        )

    st.markdown("---")

    # View Options
    st.subheader("View Options")
    view_mode = st.radio("Display Mode", options=["Table View", "Card View"], index=1)  # Default to Card View

# Main Area with Tabs
tab1, tab2 = st.tabs(["📊 Calculator", "📖 How To Guide"])

with tab1:
    st.title("🎯 Covering the Queen Calculator")

    # Different display based on input mode
    if input_mode == "Contracts + Stop Loss":
        # Header with position summary
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Asset", selected_asset)
        with col2:
            st.metric("Contracts", total_contracts)
        with col3:
            st.metric("Stop Loss", f"{stop_loss_points:.2f} pts")
        with col4:
            st.metric("Total Risk", f"${total_risk:.2f}")
    
        st.markdown("---")
    
        # Calculate and display results
        if calculation_mode == "Both Methods":
            col_left, col_right = st.columns(2)
    
            with col_left:
                st.subheader("👑 Covering the Queen")
                df_position = calculate_all_scenarios(
                    total_contracts, stop_loss_points, value_per_point,
                    "Covering the Queen", cash_flow_amount
                )
    
                if view_mode == "Table View":
                    st.dataframe(df_position, width='stretch')
                else:
                    for _, row in df_position.iterrows():
                        with st.container():
                            st.markdown(f"**Close {int(row['Contracts to Close'])} Contracts** (Remaining: {int(row['Remaining Contracts'])})")
                            if enable_cashflow:
                                col1, col2, col3 = st.columns(3)
                                col1.metric("Base Points", f"{row['Points (No Cash Flow)']:.2f}")
                                col2.metric("With Cash Flow", f"{row['Points (With Cash Flow)']:.2f}")
                                col3.metric("Total Profit", row['Total Profit'])
                            else:
                                st.metric("Points Needed", f"{row['Points Needed']:.2f}")
                            st.markdown("---")
    
            with col_right:
                st.subheader("💰 Initial Balance Coverage")
                df_dollar = calculate_all_scenarios(
                    total_contracts, stop_loss_points, value_per_point,
                    "Initial Balance Coverage", cash_flow_amount
                )
    
                if view_mode == "Table View":
                    st.dataframe(df_dollar, width='stretch')
                else:
                    for _, row in df_dollar.iterrows():
                        with st.container():
                            st.markdown(f"**Close {int(row['Contracts to Close'])} Contracts** (Remaining: {int(row['Remaining Contracts'])})")
                            if enable_cashflow:
                                col1, col2, col3 = st.columns(3)
                                col1.metric("Base Points", f"{row['Points (No Cash Flow)']:.2f}")
                                col2.metric("With Cash Flow", f"{row['Points (With Cash Flow)']:.2f}")
                                col3.metric("Total Profit", row['Total Profit'])
                            else:
                                st.metric("Points Needed", f"{row['Points Needed']:.2f}")
                            st.markdown("---")
    
        else:
            # Single method display
            method = calculation_mode
            st.subheader(f"{'👑 Covering the Queen' if method == 'Covering the Queen' else '💰 Initial Balance Coverage'}")
    
            df = calculate_all_scenarios(
                total_contracts, stop_loss_points, value_per_point,
                method, cash_flow_amount
            )
    
            if view_mode == "Table View":
                st.dataframe(df, width='stretch', height=600)
    
                # Export button
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Results as CSV",
                    data=csv,
                    file_name=f"covering_queen_{selected_asset}_{method.replace(' ', '_')}.csv",
                    mime="text/csv"
                )
            else:
                # Card view
                num_cols = 3
                rows = [df.iloc[i:i+num_cols] for i in range(0, len(df), num_cols)]
    
                for row_data in rows:
                    cols = st.columns(num_cols)
                    for idx, (_, row) in enumerate(row_data.iterrows()):
                        with cols[idx]:
                            with st.container():
                                st.markdown(f"### Close {int(row['Contracts to Close'])} Contracts")
                                st.markdown(f"*Remaining: {int(row['Remaining Contracts'])}*")
    
                                if enable_cashflow:
                                    st.metric("📍 Base Points", f"{row['Points (No Cash Flow)']:.2f}")
                                    st.metric("💵 With Cash Flow", f"{row['Points (With Cash Flow)']:.2f}")
                                    st.metric("✨ Total Profit", row['Total Profit'])
                                else:
                                    st.metric("📍 Points Needed", f"{row['Points Needed']:.2f}")
                                    dollar_value = row['Points Needed'] * value_per_point * int(row['Contracts to Close'])
                                    st.metric("💰 Dollar Value", f"${dollar_value:.2f}")
    
                                st.markdown("---")
    
    else:  # Dollar Risk mode
        # Header
        st.subheader(f"💰 Risk: ${risk_amount:.2f} | {selected_asset} (${value_per_point:.2f}/point)")
        st.markdown("---")
    
        # Generate stop loss scenarios
        import numpy as np
        sl_values = np.arange(min_sl, max_sl + sl_increment, sl_increment)
    
        for sl in sl_values:
            # Calculate contracts for this SL
            contracts = calculate_contracts_from_risk(risk_amount, sl, value_per_point)
    
            if contracts < 2:
                continue  # Skip if less than minimum contracts
    
            # Create expander for this SL
            with st.expander(f"**{sl:.1f} Point Stop Loss → {contracts} Contracts**"):
                # Calculate scenarios for this configuration
                if calculation_mode == "Both Methods":
                    col_left, col_right = st.columns(2)
    
                    with col_left:
                        st.markdown("**👑 Covering the Queen**")
                        df_queen = calculate_all_scenarios(
                            contracts, sl, value_per_point,
                            "Covering the Queen", cash_flow_amount
                        )
                        if view_mode == "Table View":
                            st.dataframe(df_queen, width='stretch')
                        else:
                            # Compact card view with columns
                            num_cols = 3
                            rows_data = [df_queen.iloc[i:i+num_cols] for i in range(0, len(df_queen), num_cols)]
                            for row_data in rows_data:
                                cols = st.columns(num_cols)
                                for idx, (_, row) in enumerate(row_data.iterrows()):
                                    with cols[idx]:
                                        if enable_cashflow:
                                            st.caption(f"Close {int(row['Contracts to Close'])} → Rem: {int(row['Remaining Contracts'])}")
                                            st.write(f"**{row['Points (With Cash Flow)']:.2f} pts**")
                                            st.caption(f"Base: {row['Points (No Cash Flow)']:.2f}")
                                        else:
                                            st.caption(f"Close {int(row['Contracts to Close'])} → Rem: {int(row['Remaining Contracts'])}")
                                            st.write(f"**{row['Points Needed']:.2f} pts**")
    
                    with col_right:
                        st.markdown("**💰 Initial Balance Coverage**")
                        df_balance = calculate_all_scenarios(
                            contracts, sl, value_per_point,
                            "Initial Balance Coverage", cash_flow_amount
                        )
                        if view_mode == "Table View":
                            st.dataframe(df_balance, width='stretch')
                        else:
                            # Compact card view with columns
                            num_cols = 3
                            rows_data = [df_balance.iloc[i:i+num_cols] for i in range(0, len(df_balance), num_cols)]
                            for row_data in rows_data:
                                cols = st.columns(num_cols)
                                for idx, (_, row) in enumerate(row_data.iterrows()):
                                    with cols[idx]:
                                        if enable_cashflow:
                                            st.caption(f"Close {int(row['Contracts to Close'])} → Rem: {int(row['Remaining Contracts'])}")
                                            st.write(f"**{row['Points (With Cash Flow)']:.2f} pts**")
                                            st.caption(f"Base: {row['Points (No Cash Flow)']:.2f}")
                                        else:
                                            st.caption(f"Close {int(row['Contracts to Close'])} → Rem: {int(row['Remaining Contracts'])}")
                                            st.write(f"**{row['Points Needed']:.2f} pts**")
                else:
                    # Single method
                    df = calculate_all_scenarios(
                        contracts, sl, value_per_point,
                        calculation_mode, cash_flow_amount
                    )
                    if view_mode == "Table View":
                        st.dataframe(df, width='stretch')
                    else:
                        # Compact card view with columns
                        num_cols = 3
                        rows_data = [df.iloc[i:i+num_cols] for i in range(0, len(df), num_cols)]
                        for row_data in rows_data:
                            cols = st.columns(num_cols)
                            for idx, (_, row) in enumerate(row_data.iterrows()):
                                with cols[idx]:
                                    if enable_cashflow:
                                        st.caption(f"Close {int(row['Contracts to Close'])} → Rem: {int(row['Remaining Contracts'])}")
                                        st.write(f"**{row['Points (With Cash Flow)']:.2f} pts**")
                                        st.caption(f"Base: {row['Points (No Cash Flow)']:.2f} | {row['Total Profit']}")
                                    else:
                                        st.caption(f"Close {int(row['Contracts to Close'])} → Rem: {int(row['Remaining Contracts'])}")
                                        st.write(f"**{row['Points Needed']:.2f} pts**")
    
    # Footer
    st.markdown("---")
    st.caption("💡 **Tip:** Green scenarios are most realistic (≤2x stop), yellow are moderate (2-4x stop), red are difficult (>4x stop)")

with tab2:
    st.title("📖 How To Guide")

    st.markdown("## What is 'Covering the Queen'?")
    st.write("""
    **Covering the Queen** is a trading strategy where you close a portion of your contracts to eliminate or reduce your risk on the remaining position.
    This calculator helps you find the exact price level needed to make your trade risk-free or recover your initial investment.
    """)

    st.markdown("---")
    st.markdown("## Input Modes")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📊 Contracts + Stop Loss Mode")
        st.write("""
        **When to use:** When you know exactly how many contracts you're trading and where your stop loss is.

        **How it works:**
        - Enter total contracts
        - Enter stop loss in points
        - View scenarios for partial exits

        **Example:** Trading 10 MNQ contracts with a 6-point stop.
        """)

    with col2:
        st.markdown("### 💰 Dollar Risk + Explore SL Mode")
        st.write("""
        **When to use:** When you want to risk a specific dollar amount and compare different stop loss sizes.

        **How it works:**
        - Enter your dollar risk amount
        - Set stop loss range (min/max/increment)
        - Expand each SL to see scenarios

        **Example:** Risk $200, compare 5pt to 20pt stops.
        """)

    st.markdown("---")
    st.markdown("## Calculation Methods")

    st.markdown("### 👑 Covering the Queen (TRUE Risk-Free)")
    st.write("""
    **What it does:** Calculates the price level where closing X contracts generates enough profit to equal the risk on your remaining contracts.

    **Formula:** `Points = (Remaining Contracts × Stop Loss) / Contracts to Close`

    **Example:**
    - Position: 2 contracts NQ, 10-point stop ($20/point)
    - Total risk: $400
    - Close 1 contract at **10 points** = $200 profit
    - Remaining: 1 contract with 10pt stop = $200 risk
    - **Result: Risk-free!** (Profit = Remaining Risk)
    """)

    st.markdown("### 💰 Initial Balance Coverage (Full Recovery)")
    st.write("""
    **What it does:** Calculates the price level where closing X contracts recovers your ENTIRE initial dollar risk.

    **Formula:** `Points = Total Risk $ / (Contracts to Close × Value Per Point)`

    **Example:**
    - Position: 2 contracts NQ, $400 total risk
    - Close 1 contract at **20 points** = $400 recovered
    - **Result:** Entire initial risk recovered, remaining contracts are pure profit!
    """)

    st.markdown("---")
    st.markdown("## Input Fields Guide")

    with st.expander("🎯 Asset Selection"):
        st.write("""
        - **ES/MES:** S&P 500 futures (E-mini/Micro)
        - **NQ/MNQ:** NASDAQ-100 futures (E-mini/Micro)
        - **YM/MYM:** Dow futures (E-mini/Micro)

        Each asset has different tick values and value per point shown below the selector.
        """)

    with st.expander("📈 Total Contracts"):
        st.write("""
        Number of contracts in your position. Minimum is 2 (you need at least 1 to close and 1 remaining).
        """)

    with st.expander("🎚️ Stop Loss (Points)"):
        st.write("""
        Your stop loss distance in **points**, not ticks.
        - NQ/MNQ: 4 ticks = 1 point
        - ES/MES: 4 ticks = 1 point
        - YM/MYM: 1 tick = 1 point
        """)

    with st.expander("💵 Dollar Risk Amount"):
        st.write("""
        The total dollar amount you want to risk on the trade. The calculator will determine how many contracts fit within this risk for each stop loss size.
        """)

    with st.expander("📊 Stop Loss Range"):
        st.write("""
        - **Min SL:** Smallest stop loss to analyze
        - **Max SL:** Largest stop loss to analyze
        - **Increment:** Step size between scenarios (2.5 or 5 points)

        Example: Min=5, Max=20, Increment=5 shows: 5pt, 10pt, 15pt, 20pt stops
        """)

    with st.expander("💸 Cash Flow Target"):
        st.write("""
        Optional additional profit on top of covering the queen.

        **Example:** Risk $200, want $50 cash flow
        - Calculator adds $50 to the required profit
        - Shows points needed to cover risk PLUS generate $50
        """)

    with st.expander("👁️ View Mode"):
        st.write("""
        - **Table View:** Spreadsheet-style with all data columns
        - **Card View:** Compact 3-column grid for easier scanning
        """)

    st.markdown("---")
    st.markdown("## Reading Results")

    st.write("""
    **"Close X → Rem: Y"** means:
    - Close **X** contracts
    - **Y** contracts remain open

    **Points Needed:** The price movement required (in your favor) to hit the target

    **With Cash Flow:** Points needed to cover queen + generate cash flow
    """)

    st.markdown("---")
    st.markdown("## Example Workflows")

    with st.expander("📝 Scenario 1: Quick Position Sizing"):
        st.write("""
        **Goal:** I want to risk $200 on MNQ with a 10-point stop

        **Steps:**
        1. Select MNQ from dropdown
        2. Choose "Contracts + Stop Loss" mode
        3. Enter stop loss: 10 points
        4. See $200 risk = 10 contracts (since $200 / (10 pts × $2) = 10)
        5. Review covering scenarios to plan exits
        """)

    with st.expander("📝 Scenario 2: Comparing Stop Loss Sizes"):
        st.write("""
        **Goal:** Risk $200 but compare different stop sizes

        **Steps:**
        1. Select MNQ
        2. Choose "Dollar Risk + Explore SL" mode
        3. Enter risk: $200
        4. Set range: Min=5, Max=20, Increment=5
        5. Expand each stop loss to see:
           - How many contracts possible
           - Covering scenarios for that configuration
        6. Pick the stop that fits your strategy
        """)

    with st.expander("📝 Scenario 3: Planning Scale-Out Strategy"):
        st.write("""
        **Goal:** Plan multi-level exits to lock in profits

        **Steps:**
        1. Enter your full position (e.g., 15 contracts)
        2. Enter your stop loss
        3. Review the scenarios table
        4. Pick multiple exit levels:
           - Close 5 at 12pts → Covering the Queen (risk-free)
           - Close 5 more at 18pts → Initial Balance (recovered all $)
           - Let remaining 5 run for max profit!
        """)

    st.markdown("---")
    st.info("💡 **Pro Tip:** Use 'Both Methods' to see Covering the Queen and Initial Balance side-by-side for complete exit strategy planning!")
