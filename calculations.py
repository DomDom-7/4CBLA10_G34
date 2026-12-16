"""4CBLA10 · Group 34. Run with python -m streamlit run cart_app.py."""
from math import sqrt

import plotly.graph_objects as go
import streamlit as st

# 1. Motion after release, using metres, seconds and dimensionless coefficients.
G = 9.81


def stopping_distance(speed, coefficient):
    return speed**2 / (2 * G * coefficient)


def required_speed(distance, coefficient):
    return sqrt(2 * G * coefficient * distance)


# 2. Keep the team's target range and add a measured speed and two sliders.
st.set_page_config(page_title="Group 34 · Cart stopping distance", layout="wide")
with st.sidebar:
    st.header("Test conditions")
    target = st.number_input("Target distance (m)", 1.0, 2.0, 1.5, 0.01)
    speed = st.number_input("Speed at release (m/s)", min_value=0.0,
                            value=0.8, step=0.01, format="%.3f")
    st.caption("Measure both speed and distance from the point where the launcher stops pushing.")
    st.divider()
    st.subheader("Surface coefficients")
    c_rr = st.slider("Rolling resistance (Cᵣᵣ)", 0.001, 0.100, 0.020, 0.001,
                     format="%.3f", help="Effective resistance for freely rolling wheels.")
    mu_k = st.slider("Sliding friction (μₖ)", 0.01, 1.00, 0.30, 0.01,
                     format="%.2f", help="Kinetic friction between locked wheels and the floor.")
    st.caption("Both values are dimensionless. The defaults are examples. Replace them with test data.")

# 3. Compare the same release under two separate conditions.
st.caption("4CBLA10   /   GROUP 34   /   LAUNCHING MECHANISM")
st.title("Cart stopping distance")
st.write("Use **free rolling** for a cart that coasts. The **locked-wheel skid** shows what "
         "would happen if all wheels slid across the floor for the entire run.")

cases = [
    ("Free rolling", c_rr, "#00877F", "solid"),
    ("Locked-wheel skid", mu_k, "#D97706", "dash"),
]
chart = go.Figure()
for column, (name, coefficient, color, style) in zip(st.columns(2), cases):
    stop = stopping_distance(speed, coefficient)
    error_cm = (stop - target) * 100
    with column.container(border=True):
        st.subheader(name)
        left, right = st.columns(2)
        left.metric("Predicted stop", f"{stop:.3f} m")
        right.metric("Speed for target", f"{required_speed(target, coefficient):.3f} m/s")
        if abs(error_cm) < 0.05:
            st.write("At the target to the nearest millimetre.")
        else:
            direction = "past" if error_cm > 0 else "short of"
            st.write(f"**{abs(error_cm):.1f} cm** {direction} the {target:.2f} m target.")

    # Sample the path at equal time intervals under constant deceleration.
    fractions = [i / 100 for i in range(101)]
    chart.add_scatter(
        x=[stop * (2 * t - t**2) for t in fractions],
        y=[speed * (1 - t) for t in fractions],
        name=name, mode="lines", line=dict(color=color, width=3, dash=style),
        hovertemplate="%{x:.3f} m · %{y:.3f} m/s<extra>%{fullData.name}</extra>",
    )
    chart.add_scatter(x=[stop], y=[0], mode="markers", showlegend=False,
                      marker=dict(color=color, size=10), name=name,
                      hovertemplate="Stop at %{x:.3f} m<extra>%{fullData.name}</extra>")

# 4. Show the target and both stopping points on the same distance axis.
chart.add_vline(x=target, line_dash="dot", line_color="#8593A5",
                annotation_text=f"Target {target:.2f} m", annotation_position="top left")
farthest = max(target, stopping_distance(speed, min(c_rr, mu_k)))
chart.update_layout(
    height=350, margin=dict(l=10, r=20, t=15, b=10),
    legend=dict(orientation="h", y=1.04, x=0),
    xaxis=dict(title="Distance from release (m)", range=[-0.015 * farthest, 1.06 * farthest]),
    yaxis=dict(title="Speed (m/s)", range=[-0.04 * max(speed, 0.1), 1.15 * max(speed, 0.1)]),
)
st.plotly_chart(chart, width="stretch", config={"displayModeBar": False})

# 5. Estimate a coefficient from one independent trial.
with st.expander("Calibrate with a measured run"):
    st.write("Choose a run with one type of motion throughout. Enter the measured distance, "
             "even if it differs from the target. Repeat for several trials and average the estimates.")
    mode = st.radio("Observed motion", ["Free rolling", "Locked-wheel skid"], horizontal=True)
    a, b = st.columns(2)
    test_speed = a.number_input("Measured release speed (m/s)", min_value=0.001,
                                value=None, step=0.01, format="%.3f")
    test_stop = b.number_input("Measured stopping distance (m)", min_value=0.001,
                               value=None, step=0.01, format="%.3f")
    if test_speed and test_stop:
        estimate = test_speed**2 / (2 * G * test_stop)
        label = "Effective Cᵣᵣ" if mode == "Free rolling" else "μₖ"
        st.metric(label, f"{estimate:.4f}")
        st.caption("Use the estimate in the matching sidebar slider. Check the units if it falls outside the range.")

with st.expander("Equations and assumptions"):
    st.latex(r"d_{\mathrm{stop}}=\frac{v_0^2}{2 g c} \qquad v_{\mathrm{required}}=\sqrt{2 g c d_{\mathrm{target}}}")
    st.write("Use c = Cᵣᵣ for rolling or c = μₖ for a full skid. The model assumes a level "
             "floor, constant deceleration and negligible air drag. It ignores wheel inertia "
             "and treats bearing losses as part of the measured rolling coefficient. "
             "It does not model a transition from skidding to rolling or the launcher's internal motion.")
