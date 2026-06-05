import streamlit as st
import pandas as pd
from io import BytesIO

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
    edited_B = st.data_editor(df_template.copy(), key="grid_B", hide_index=True)

# -----------------------------------------------------------------------------
# CALCULATION ENGINE
# -----------------------------------------------------------------------------
def calculate_scenario_costs(df, episodes, months):
    df["Total Monthly Cost (£)"] = df["Monthly Salary (£)"] * (df["Default Allocation (%)"] / 100)
    base_total_cost = df["Total Monthly Cost (£)"].sum() * months
    
    discount_applied = 0.0
    if enable_scaling and episodes > base_episode_threshold:
        multiplier = episodes / base_episode_threshold
        if multiplier >= 2:
            discount_applied = scale_discount
            
    final_cost = base_total_cost * (1 - discount_applied)
    cost_per_ep = final_cost / episodes if episodes > 0 else 0
    
    return final_cost, cost_per_ep, discount_applied, df

cost_A, per_ep_A, discount_A, final_df_A = calculate_scenario_costs(edited_A, scenA_episodes, scenA_months)
cost_B, per_ep_B, discount_B, final_df_B = calculate_scenario_costs(edited_B, scenB_episodes, scenB_months)

# -----------------------------------------------------------------------------
# SUMMARY REPORT & COMPARISON
# -----------------------------------------------------------------------------
st.markdown("---")
st.subheader("📋 Automated Summary Report")

metric_1, metric_2, metric_3 = st.columns(3)

with metric_1:
    st.metric(label="Scenario A Total Budget", value=f"£{cost_A:,.2f}", delta=f"£{per_ep_A:,.2f} / Episode")
with metric_2:
    budget_delta = cost_B - cost_A
    st.metric(label="Scenario B Total Budget", value=f"£{cost_B:,.2f}", delta=f"£{budget_delta:,.2f} vs Scenario A", delta_color="inverse")
with metric_3:
    efficiency = ((per_ep_A - per_ep_B) / per_ep_A * 100) if per_ep_A > 0 else 0
    st.metric(label="Cost Efficiency per Episode", value=f"{efficiency:.1f}% Improvement", delta=f"£{per_ep_B:,.2f} / Episode (B)")

# Summary table setup
summary_data = {
    "Metric": ["Episode Count", "Duration (Months)", "Total Budget", "Cost Per Episode", "Volume Discount Applied"],
    "Scenario A (Baseline)": [scenA_episodes, scenA_months, f"£{cost_A:,.2f}", f"£{per_ep_A:,.2f}", f"{discount_A*100:.0f}%"],
    "Scenario B (Speculative)": [scenB_episodes, scenB_months, f"£{cost_B:,.2f}", f"£{per_ep_B:,.2f}", f"{discount_B*100:.0f}%"]
}
df_summary = pd.DataFrame(summary_data)
st.table(df_summary)

# -----------------------------------------------------------------------------
# NEW EXCEL EXPORT ENGINE
# -----------------------------------------------------------------------------
st.markdown("---")
st.subheader("📥 Export Configuration")

def to_excel(df_sum, df_staff_a, df_staff_b):
    output = BytesIO()
    # Using openpyxl (standard Excel engine)
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_sum.to_excel(writer, sheet_name='Executive Summary', index=False)
        df_staff_a.to_excel(writer, sheet_name='Scenario A Staffing', index=False)
        df_staff_b.to_excel(writer, sheet_name='Scenario B Staffing', index=False)
    processed_data = output.getvalue()
    return processed_data

excel_data = to_excel(df_summary, final_df_A, final_df_B)

st.download_button(
    label="🟢 Download Multi-Tab Excel Report",
    data=excel_data,
    file_name="moonbug_speculative_budget_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
