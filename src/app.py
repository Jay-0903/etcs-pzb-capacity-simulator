import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

from braking_curves import TRAINS, effective_decel, braking_distance, braking_curve
from headway_capacity import calculate_headway

st.set_page_config(page_title="ETCS Level 2 vs. PZB Simulator", layout="wide")

st.title("ETCS Level 2 vs. Legacy PZB Capacity Simulator")
st.caption("Interactive corridor braking-curve and headway model based on ERA Subset-026 principles.")

# Sidebar controls
st.sidebar.header("Simulation Parameters")
selected_train = st.sidebar.selectbox("Train Profile", list(TRAINS.keys()))
profile = TRAINS[selected_train]

v_max = st.sidebar.slider("Operating Speed [km/h]", min_value=60, max_value=320, value=int(profile["v_max_kmh"]), step=10)
gradient = st.sidebar.slider("Track Gradient [‰] (+ uphill / - downhill)", min_value=-25.0, max_value=25.0, value=0.0, step=1.0)
block_etcs = st.sidebar.slider("ETCS L2 Block Length [m]", min_value=400, max_value=2000, value=1000, step=100)
block_pzb = st.sidebar.slider("Legacy PZB/Ks Block Length [m]", min_value=1000, max_value=2500, value=1500, step=100)

train_lengths = {
    "ICE 3 (High-Speed)": 200,
    "Regional EMU (Desiro)": 100,
    "Heavy Freight": 600,
}
t_len = train_lengths[selected_train]

# Effective decelerations
a_etcs_eff = effective_decel(profile["a_etcs"], gradient, profile["f_p"])
a_pzb_eff = effective_decel(profile["a_pzb"], gradient, profile["f_p"])

# Stopping distances
s_etcs = braking_distance(v_max, a_etcs_eff, profile["t_react_etcs"])
s_pzb = braking_distance(v_max, a_pzb_eff, profile["t_react_pzb"])
dist_saving_pct = ((s_pzb - s_etcs) / s_pzb) * 100

# Headways & capacities
h_pzb = calculate_headway(v_max, a_pzb_eff, profile["t_react_pzb"], t_len, block_pzb, moving_block=False)
h_etcs = calculate_headway(v_max, a_etcs_eff, profile["t_react_etcs"], t_len, block_etcs, moving_block=False)
h_mb = calculate_headway(v_max, a_etcs_eff, profile["t_react_etcs"], t_len, 0, moving_block=True)

tph_pzb = 3600.0 / h_pzb
tph_etcs = 3600.0 / h_etcs
tph_mb = 3600.0 / h_mb
cap_gain_pct = ((tph_etcs - tph_pzb) / tph_pzb) * 100

# Key KPIs
col1, col2, col3, col4 = st.columns(4)
col1.metric("ETCS L2 Braking Distance", f"{s_etcs:,.0f} m", f"-{dist_saving_pct:.1f}% vs. PZB")
col2.metric("PZB/Ks Braking Distance", f"{s_pzb:,.0f} m")
col3.metric("ETCS L2 Capacity", f"{tph_etcs:.1f} trains/h", f"+{cap_gain_pct:.1f}% vs. PZB")
col4.metric("Moving Block Capacity", f"{tph_mb:.1f} trains/h", f"{h_mb:.1f} s headway")

st.divider()

# Side-by-side charts
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Braking Curves to End of Authority (EoA)")
    d_etcs, v_etcs = braking_curve(v_max, a_etcs_eff, profile["t_react_etcs"])
    d_pzb, v_pzb = braking_curve(v_max, a_pzb_eff, profile["t_react_pzb"])

    fig1, ax1 = plt.subplots(figsize=(7, 4.5))
    ax1.plot(-d_etcs, v_etcs, label="ETCS Level 2", color=profile["color"], linewidth=2.2)
    ax1.plot(-d_pzb, v_pzb, label="Legacy PZB/Ks", color=profile["color"], linestyle="--", alpha=0.7)
    ax1.axvline(0, color="black", linestyle=":", linewidth=1.2, label="EoA")
    ax1.set_xlabel("Distance to EoA [m]")
    ax1.set_ylabel("Speed [km/h]")
    ax1.set_title(f"{selected_train} @ {v_max} km/h ({gradient:+.1f} ‰)")
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend()
    plt.tight_layout()
    st.pyplot(fig1)

with chart_col2:
    st.subheader("Theoretical Corridor Capacity")
    labels = ["PZB / Ks", "ETCS L2\n(Fixed Block)", "ETCS L2\n(Moving Block)"]
    values = [tph_pzb, tph_etcs, tph_mb]
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]

    fig2, ax2 = plt.subplots(figsize=(7, 4.5))
    bars = ax2.bar(labels, values, color=colors, width=0.55)
    for bar in bars:
        y = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, y + 0.8, f"{y:.1f}", ha="center", va="bottom", fontweight="bold")
    ax2.set_ylabel("Capacity [trains / hour / direction]")
    ax2.set_title("Throughput Comparison")
    ax2.set_ylim(0, max(values) * 1.2)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    st.pyplot(fig2)