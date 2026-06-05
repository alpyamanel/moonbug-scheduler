import streamlit as st
import pandas as pd

# Set page config for a professional look
st.set_page_config(page_title="Moonbug AI-Assisted Scheduling & Budgeting", layout="wide")

# Title and Overview
st.title("🎬 Moonbug Entertainment: Speculative Scheduling & Budgeting Tool")
st.caption("AI-Assisted Production Planning Prototype")
st.markdown("---")

# -----------------------------------------------------------------------------
# SIDEBAR: Global Parameters & Rules (The "AI/Rule Engine" Engine)
# -----------------------------------------------------------------------------
st.sidebar.header("🛠️ Global Production Rules")

# Economy of Scale rules
st.sidebar.subheader("Economy of Scale Discounts")
enable_scaling = st.sidebar.checkbox("Apply Volume Efficiencies", value=True)
base_episode_threshold = st.sidebar.number_input("Base Episode Threshold", value=26)
scale_discount = st.sidebar.slider("Cost Discount per tier above threshold (%)", 0, 30, 10) / 100

# Default Staffing Roles & Salaries (Editable Template)
st.sidebar.subheader("Staffing & Salary Templates (Monthly)")
default_staff_data = {
    "Role": ["Producer", "Production Coordinator", "Art Director", "Lead Animator"],
    "Monthly Salary (£)": [6000, 3500, 5500, 5000],
    "Default Allocation (%)": [70, 50, 100, 100]
}
df_template = pd.DataFrame(default_staff_data)

# -----------------------------------------------------------------------------
# MAIN INTERFACE: Scenario Planner
# -----------------------------------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Scenario A (Baseline)")
    scenA_episodes = st.number_input("Episode Count (A)", value=26, step=1, key="ep_A")
    scenA_months = st.number_input("Production Duration (Months) (A)", value=6, step=1, key="mo_A")
    
with col2:
    st.subheader("📈 Scenario B (Speculative)")
    scenB_episodes = st.number_input("Episode Count (B)", value=52, step=1, key="ep_B")
    scenB_months = st.number_input("Production Duration (Months) (B)", value=10, step=1, key="mo_B")

st.markdown("---")
st.subheader("👥 Staffing Allocation & Cost Recalculation")
st.info("Adjust the staffing allocations below. The tool dynamically recalculates costs and applies economies of scale.")

# Editable Data Editors for both scenarios
edit_col1, edit_col2 = st.columns(2)

with edit_col1:
    st.markdown("**Scenario A Staffing**")
    edited_A = st.data_editor(df_template.copy(), key="grid_A", hide_index=True)

with edit_col2:
    st.markdown("**Scenario B Staffing**")
    # Pre-fill Scenario B with same structure for easy comparison
    edited_B = st.data_editor(df_template.copy(), key="grid_B", hide_index=True)

# -----------------------------------------------------------------------------
# CALCULATION ENGINE
# -----------------------------------------------------------------------------
def calculate_scenario_costs(df, episodes, months):
    # Calculate base staffing cost per month
    df["Total Monthly Cost (£)"] = df["Monthly Salary (£)"] * (df["Default Allocation (%)"] / 100)
    base_total_cost = df["Total Monthly Cost (£)"].sum() * months
    
    # Apply economy of scale logic
    discount_applied = 0.0
    if enable_scaling and episodes > base_episode_threshold:
        # Simple tier logic: if episodes double the threshold, apply the discount
        multiplier = episodes / base_episode_threshold
        if multiplier >= 2:
            discount_applied = scale_discount
            
    final_cost = base_total_cost * (1 - discount_applied)
    cost_per_ep = final_cost / episodes if episodes > 0 else 0
    
    return final_cost, cost_per_ep, discount_applied

cost_A, per_ep_A, discount_A = calculate_scenario_costs(edited_A, scenA_episodes, scenA_months)
cost_B, per_ep_B, discount_B = calculate_scenario_costs(edited_B, scenB_episodes, scenB_months)

# -----------------------------------------------------------------------------
# SUMMARY REPORT & COMPARISON
# -----------------------------------------------------------------------------
st.markdown("---")
st.subheader("📋 Automated Summary Report")

# Metrics Display
metric_1, metric_2, metric_3 = st.columns(3)

with metric_1:
    st.metric(
        label="Scenario A Total Budget", 
        value=f"£{cost_A:,.2f}", 
        delta=f"£{per_ep_A:,.2f} / Episode"
    )
with metric_2:
    # Calculate variance for the delta indicator
    budget_delta = cost_B - cost_A
    st.metric(
        label="Scenario B Total Budget", 
        value=f"£{cost_B:,.2f}", 
        delta=f"£{budget_delta:,.2f} vs Scenario A",
        delta_color="inverse"
    )
with metric_3:
    efficiency = ((per_ep_A - per_ep_B) / per_ep_A * 100) if per_ep_A > 0 else 0
    st.metric(
        label="Cost Efficiency per Episode", 
        value=f"{efficiency:.1f}% Improvement",
        delta=f"£{per_ep_B:,.2f} / Episode (B)"
    )

# Quick Insights Block (The "AI Assistant" Narrative)
st.markdown("### 🤖 Assistant Insights")
if scenB_episodes > scenA_episodes and per_ep_B < per_ep_A:
    st.success(
        f"**Economy of Scale Achieved:** Increasing content volume to **{scenB_episodes} episodes** "
        f"reduced the per-episode cost by **{efficiency:.1f}%** (from £{per_ep_A:,.2f} down to £{per_ep_B:,.2f}). "
        f"This is driven by a {discount_B*100:.0f}% structural volume discount and longer timeline amortization."
    )
else:
    st.warning("No significant scale efficiencies detected between these configurations. Review timeline durations or episode thresholds.")

# Comparison Table Data
summary_data = {
    "Metric": ["Episode Count", "Duration (Months)", "Total Budget", "Cost Per Episode", "Volume Discount Applied"],
    "Scenario A (Baseline)": [scenA_episodes, scenA_months, f"£{cost_A:,.2f}", f"£{per_ep_A:,.2f}", f"{discount_A*100:.0f}%"],
    "Scenario B (Speculative)": [scenB_episodes, scenB_months, f"£{cost_B:,.2f}", f"£{per_ep_B:,.2f}", f"{discount_B*100:.0f}%"]
}
st.table(pd.DataFrame(summary_data))