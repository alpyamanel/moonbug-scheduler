import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="Moonbug AI-Assisted Scheduling & Budgeting", layout="wide")

# Title and Overview
st.title("🎬 Moonbug Entertainment: Speculative Scheduling & Budgeting Tool")
st.caption("AI-Assisted Production Planning Prototype with Version Control")
st.markdown("---")

# -----------------------------------------------------------------------------
# VERSION CONTROL STORAGE INITIALIZATION
# -----------------------------------------------------------------------------
# Initialize session storage to remember versions across changes
if "saved_versions" not in st.session_state:
    st.session_state.saved_versions = {}

# Default Base Template Data
default_staff_data = {
    "Role": ["Producer", "Production Coordinator", "Art Director", "Lead Animator"],
    "Monthly Salary (£)": [6000, 3500, 5500, 5000],
    "Default Allocation (%)": [70, 50, 100, 100]
}
df_template = pd.DataFrame(default_staff_data)

# -----------------------------------------------------------------------------
# SIDEBAR: Save/Load & Global Parameters
# -----------------------------------------------------------------------------
st.sidebar.header("💾 Version Controller")

# A. Save Current State
st.sidebar.subheader("Save Current Setup")
version_name_input = st.sidebar.text_input("Name this version", placeholder="e.g., Frozen Spec V1")

# B. Load Setup Dropdown
st.sidebar.subheader("Load Existing Version")
if st.session_state.saved_versions:
    available_versions = ["-- Select Version --"] + list(st.session_state.saved_versions.keys())
else:
    available_versions = ["No versions saved yet"]

selected_version = st.sidebar.selectbox("Choose a version to load", options=available_versions)

# Global Rules Layout
st.sidebar.markdown("---")
st.sidebar.header("🛠️ Global Production Rules")
enable_scaling = st.sidebar.checkbox("Apply Volume Efficiencies", value=True)
base_episode_threshold = st.sidebar.number_input("Base Episode Threshold", value=26)
scale_discount = st.sidebar.slider("Cost Discount per tier above threshold (%)", 0, 30, 10) / 100

# -----------------------------------------------------------------------------
# MAIN INTERFACE: Load Settings Trigger
# -----------------------------------------------------------------------------
# Default initial values
init_ep_A, init_mo_A = 26, 6
init_ep_B, init_mo_B = 52, 10
init_staff_A, init_staff_B = df_template.copy(), df_template.copy()

# Override initial data if a version is selected from the dropdown
if selected_version and selected_version != "-- Select Version --" and selected_version != "No versions saved yet":
    v_data = st.session_state.saved_versions[selected_version]
    init_ep_A = v_data["scenA_episodes"]
    init_mo_A = v_data["scenA_months"]
    init_ep_B = v_data["scenB_episodes"]
    init_mo_B = v_data["scenB_months"]
    init_staff_A = v_data["edited_A"]
    init_staff_B = v_data["edited_B"]
    st.sidebar.success(f"Loaded: {selected_version}")

col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Scenario A (Baseline)")
    scenA_episodes = st.number_input("Episode Count (A)", value=init_ep_A, step=1, key="ep_A")
    scenA_months = st.number_input("Production Duration (Months) (A)", value=init_mo_A, step=1, key="mo_A")
    
with col2:
    st.subheader("📈 Scenario B (Speculative)")
    scenB_episodes = st.number_input("Episode Count (B)", value=init_ep_B, step=1, key="ep_B")
    scenB_months = st.number_input("Production Duration (Months) (B)", value=init_mo_B, step=1, key="mo_B")

st.markdown("---")
st.subheader("👥 Staffing Allocation & Cost Recalculation")

edit_col1, edit_col2 = st.columns(2)

with edit_col1:
    st.markdown("**Scenario A Staffing**")
    edited_A = st.data_editor(init_staff_A, key="grid_A", hide_index=True)

with edit_col2:
    st.markdown("**Scenario B Staffing**")
    edited_B = st.data_editor(init_staff_B, key="grid_B", hide_index=True)

# Save logic triggered by a button click
if st.sidebar.button("✨ Save Version Workspace"):
    if version_name_input.strip() == "":
        st.sidebar.error("Please enter a version name first!")
    else:
        st.session_state.saved_versions[version_name_input] = {
            "scenA_episodes": scenA_episodes,
            "scenA_months": scenA_months,
            "scenB_episodes": scenB_episodes,
            "scenB_months": scenB_months,
            "edited_A": edited_A,
            "edited_B": edited_B
        }
        st.sidebar.success(f"Saved snapshot as '{version_name_input}'!")
        st.rerun()

# -----------------------------------------------------------------------------
# CALCULATION ENGINE
# -----------------------------------------------------------------------------
def calculate_scenario_costs(df, episodes, months):
    # Ensure working on fresh allocations copies
    df_calc = df.copy()
    df_calc["Total Monthly Cost (£)"] = df_calc["Monthly Salary (£)"] * (df_calc["Default Allocation (%)"] / 100)
    base_total_cost = df_calc["Total Monthly Cost (£)"].sum() * months
    
    discount_applied = 0.0
    if enable_scaling and episodes > base_episode_threshold:
        multiplier = episodes / base_episode_threshold
        if multiplier >= 2:
            discount_applied = scale_discount
            
    final_cost = base_total_cost * (1 - discount_applied)
    cost_per_ep = final_cost / episodes if episodes > 0 else 0
    
    return final_cost, cost_per_ep, discount_applied, df_calc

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

summary_data = {
    "Metric": ["Episode Count", "Duration (Months)", "Total Budget", "Cost Per Episode", "Volume Discount Applied"],
    "Scenario A (Baseline)": [scenA_episodes, scenA_months, f"£{cost_A:,.2f}", f"£{per_ep_A:,.2f}", f"{discount_A*100:.0f}%"],
    "Scenario B (Speculative)": [scenB_episodes, scenB_months, f"£{cost_B:,.2f}", f"£{per_ep_B:,.2f}", f"{discount_B*100:.0f}%"]
}
df_summary = pd.DataFrame(summary_data)
st.table(df_summary)

# -----------------------------------------------------------------------------
# EXCEL EXPORT ENGINE
# -----------------------------------------------------------------------------
st.markdown("---")
st.subheader("📥 Export Configuration")

def to_excel(df_sum, df_staff_a, df_staff_b):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_sum.to_excel(writer, sheet_name='Executive Summary', index=False)
        df_staff_a.to_excel(writer, sheet_name='Scenario A Staffing', index=False)
        df_staff_b.to_excel(writer, sheet_name='Scenario B Staffing', index=False)
    return output.getvalue()

excel_data = to_excel(df_summary, final_df_A, final_df_B)

st.download_button(
    label="🟢 Download Multi-Tab Excel Report",
    data=excel_data,
    file_name="moonbug_speculative_budget_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
