# The app displayed to the user - Frontend

import streamlit as st
import calculations as calc
import parameters as par

# Initial page configuration
st.set_page_config(page_title = '4CBL10 Group 34 Calculator', layout = 'wide', initial_sidebar_state = 'expanded')

st.title("Group 34 - Launching Mechanism Calculator")
st.header("Stopping Distance Calculator")
st.sidebar.header("Input parameters")

# Target distance slider
target_distance = st.sidebar.number_input("Target distance (m)", 
                           min_value = 1.0,
                           max_value = 2.0,
                           value = 1.5,
                           step = 0.01,
                           format = "%.2f")

# Release angle dropdown
angle_deg = st.sidebar.selectbox("Release angle (°)",
                                 options = par.AVAILABLE_ANGLES_DEG,
                                 index = 3)

# Braking configuration dropdown
configuration = st.sidebar.selectbox("Braking configuration",
                                options = ["front", "rear", "both"],
                                index = 2)

# Physical parameters - rolling resistance and kinetic friction
st.sidebar.header("Physical parameters")

# Rolling resistance
rolling_resistance = st.sidebar.number_input("Rolling resistance",
                        min_value = 0.001,
                        #max_value = xxx,
                        value = par.DEFAULT_CRR,
                        step = 0.001,
                        format = "%.3f")

# Kinetic friction
kinetic_friction = st.sidebar.number_input("Kinetic friction",
                        min_value = 0.01,
                        #max_value = xxx,
                        value = par.DEFAULT_MU_K,
                        step = 0.01,
                        format = "%.2f")

# Handling successfull and error input
try:
    results = calc.calculate_results(target_distance, angle_deg, configuration, rolling_resistance, kinetic_friction)
except ValueError as error:
    st.error(str(error))
    st.stop()

if results["feasible"]:
    st.success(results["message"])
else:
    st.warning(results["message"])
    st.stop()

# Columns for displaying values
col1, col2, col3 = st.columns(3)

col1.metric(label = "Wing nut gap", value = f"{results['wing_nut_gap'] * 1000:.2f} mm", border = True)
col2.metric(label = "Required rotations", value = f"{results['rotations']:.3f} turns", border = True)
col3.metric(label = "Braking position", value = f"{results['braking_position']:.3f} m", border = True)

st.divider()
st.subheader("Manual wing nut adjustment")
st.markdown(f"Rotate wing nut **{results['full_rotations']:.0f} full turns**,"
           f" and an additional **{results['remaining_angle']:0.1f}°** away from the stop nut.")
st.markdown(f"Wing nut gap is **{results['wing_nut_gap'] * 1000:0.2f}** mm.")
st.markdown(f"Remaining wing nut travel is **{results['remaining_travel'] * 1000:0.2f}** mm.")

if configuration == "front":
    st.info("Apply this adjustment to the front axle.")
elif configuration == "rear":
    st.info("Apply this adjustment to the rear axle.")
else:
    st.info("Apply the same adjustment to both axles.")

# Caption at the bottom explainin where the calculations are from etc.
st.divider()
st.caption("All calculations were perfomed based on the formulas from week 5's 'SSA4 - Reverse Calculations'." \
            "It is assumed only one M20 nut is used during the launch.")