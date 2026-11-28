import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="PhotonX | Optical Fiber Link Budget",
    page_icon="光",
    layout="wide"
)

st.title("🔦 PhotonX – Optical Fiber Link Budget Analysis")
st.caption("Calculate link losses, received power, maximum transmission distance and transmission status.")

st.markdown("""
Enter the optical link parameters in the sidebar. The application calculates the link budget
and generates the same three types of plots used in the MATLAB project.
""")

# -------------------- INPUT PARAMETERS --------------------
st.sidebar.header("Enter Link Parameters")

Pt = st.sidebar.number_input(
    "Transmitter Power (dBm)", value=0.0, step=0.5, format="%.2f"
)
alpha = st.sidebar.number_input(
    "Fiber Attenuation (dB/km)", min_value=0.0, value=0.2, step=0.05, format="%.3f"
)
L = st.sidebar.number_input(
    "Fiber Length (km)", min_value=0.0, value=20.0, step=1.0, format="%.2f"
)
splice_loss = st.sidebar.number_input(
    "Loss per Splice (dB)", min_value=0.0, value=0.1, step=0.05, format="%.2f"
)
N_splice = st.sidebar.number_input(
    "Number of Splices", min_value=0, value=4, step=1
)
connector_loss = st.sidebar.number_input(
    "Loss per Connector (dB)", min_value=0.0, value=0.5, step=0.05, format="%.2f"
)
N_connector = st.sidebar.number_input(
    "Number of Connectors", min_value=0, value=2, step=1
)
Pr_min = st.sidebar.number_input(
    "Receiver Sensitivity (dBm)", value=-20.0, step=1.0, format="%.2f"
)

# -------------------- CALCULATIONS --------------------
fiber_loss = alpha * L
total_splice_loss = splice_loss * N_splice
total_connector_loss = connector_loss * N_connector
fixed_loss = total_splice_loss + total_connector_loss
total_loss = fiber_loss + fixed_loss
Pr = Pt - total_loss

available_loss = Pt - Pr_min

if alpha > 0:
    max_distance = (available_loss - fixed_loss) / alpha
else:
    max_distance = np.inf if available_loss >= fixed_loss else -np.inf

transmission_success = Pr >= Pr_min
distance_possible = max_distance >= 0

# -------------------- RESULTS --------------------
st.subheader("1. Calculated Results")

c1, c2, c3 = st.columns(3)
c1.metric("Fiber Attenuation Loss", f"{fiber_loss:.2f} dB")
c2.metric("Total Splice Loss", f"{total_splice_loss:.2f} dB")
c3.metric("Total Connector Loss", f"{total_connector_loss:.2f} dB")

c4, c5, c6 = st.columns(3)
c4.metric("Total Link Loss", f"{total_loss:.2f} dB")
c5.metric("Received Optical Power", f"{Pr:.2f} dBm")
if np.isposinf(max_distance):
    max_distance_text = "Unlimited*"
elif np.isneginf(max_distance):
    max_distance_text = "Not possible"
else:
    max_distance_text = f"{max_distance:.2f} km"
c6.metric("Maximum Transmission Distance", max_distance_text)

st.caption("*With zero fiber attenuation, the simplified model has no distance-dependent fiber loss. Real-world limits are not included.")

st.subheader("2. Transmission Status")

if transmission_success:
    st.success(
        f"SUCCESSFUL TRANSMISSION — Received power ({Pr:.2f} dBm) is equal to or above "
        f"the receiver sensitivity ({Pr_min:.2f} dBm)."
    )
else:
    st.error(
        f"TRANSMISSION NOT POSSIBLE — Received power ({Pr:.2f} dBm) is below "
        f"the receiver sensitivity ({Pr_min:.2f} dBm)."
    )

if distance_possible:
    if np.isfinite(max_distance):
        st.info(f"The estimated maximum link distance for these fixed losses is {max_distance:.2f} km.")
    else:
        st.info("The simplified model gives no finite maximum distance because fiber attenuation is zero.")
else:
    st.warning("The fixed splice and connector losses already exceed the available link-loss budget. The link cannot meet receiver sensitivity, even at zero fiber length.")

# -------------------- LOSS BREAKDOWN --------------------
st.subheader("3. Link Loss Breakdown")
loss_labels = ["Fiber loss", "Splice loss", "Connector loss"]
loss_values = [fiber_loss, total_splice_loss, total_connector_loss]

fig_loss, ax_loss = plt.subplots(figsize=(8, 4))
bars = ax_loss.bar(loss_labels, loss_values)
ax_loss.set_ylabel("Loss (dB)")
ax_loss.set_title("Optical Fiber Link Loss Breakdown")
ax_loss.grid(axis="y", linestyle="--", alpha=0.4)
ax_loss.bar_label(bars, fmt="%.2f dB", padding=3)
st.pyplot(fig_loss)
plt.close(fig_loss)

# -------------------- GRAPH 1 --------------------
st.subheader("4. Graph 1 – Received Power vs Fiber Length")

# Extend the graph sufficiently to show the sensitivity crossing when possible.
if alpha > 0 and distance_possible and np.isfinite(max_distance):
    graph_end = max(150.0, L * 1.2, max_distance * 1.15, 1.0)
else:
    graph_end = max(150.0, L * 1.2, 1.0)

fiber_length = np.linspace(0, graph_end, 301)
received_power_curve = Pt - (
    alpha * fiber_length + total_splice_loss + total_connector_loss
)

fig1, ax1 = plt.subplots(figsize=(9, 4.5))
ax1.plot(fiber_length, received_power_curve, linewidth=2, label="Received Power")
ax1.axhline(Pr_min, linestyle="--", linewidth=2, label="Receiver Sensitivity")
ax1.axvline(L, linestyle=":", linewidth=1.5, label="Entered Fiber Length")
ax1.scatter([L], [Pr], zorder=3, label=f"Current link ({L:.2f} km)")
ax1.set_xlabel("Fiber Length (km)")
ax1.set_ylabel("Received Optical Power (dBm)")
ax1.set_title("Received Power vs Fiber Length")
ax1.grid(True, alpha=0.35)
ax1.legend()
st.pyplot(fig1)
plt.close(fig1)

# -------------------- GRAPH 2 --------------------
st.subheader("5. Graph 2 – Comparison of Different Attenuation Coefficients")

attenuation_values = [0.1, 0.2, 0.3, 0.5]
fig2, ax2 = plt.subplots(figsize=(9, 4.5))

for att in attenuation_values:
    power_curve = Pt - (
        att * fiber_length + total_splice_loss + total_connector_loss
    )
    ax2.plot(fiber_length, power_curve, linewidth=2, label=f"{att:.1f} dB/km")

ax2.axhline(Pr_min, color="black", linestyle="--", label="Receiver Sensitivity")
ax2.set_xlabel("Fiber Length (km)")
ax2.set_ylabel("Received Optical Power (dBm)")
ax2.set_title("Effect of Attenuation on Received Power")
ax2.grid(True, alpha=0.35)
ax2.legend(title="Attenuation")
st.pyplot(fig2)
plt.close(fig2)

# -------------------- GRAPH 3 --------------------
st.subheader("6. Graph 3 – Maximum Transmission Distance vs Attenuation")

attenuation_range = np.arange(0.1, 0.501, 0.05)
distance_values = (available_loss - fixed_loss) / attenuation_range
distance_values = np.where(distance_values >= 0, distance_values, np.nan)

fig3, ax3 = plt.subplots(figsize=(9, 4.5))
ax3.plot(
    attenuation_range,
    distance_values,
    "o-",
    linewidth=2,
    markersize=6
)
ax3.set_xlabel("Fiber Attenuation (dB/km)")
ax3.set_ylabel("Maximum Transmission Distance (km)")
ax3.set_title("Maximum Transmission Distance vs Attenuation")
ax3.grid(True, alpha=0.35)
st.pyplot(fig3)
plt.close(fig3)

# -------------------- FORMULAS --------------------
with st.expander("View formulas used"):
    st.latex(r"\text{Fiber Loss} = \alpha \times L")
    st.latex(r"\text{Splice Loss} = \text{Loss per splice} \times N_{\text{splice}}")
    st.latex(r"\text{Connector Loss} = \text{Loss per connector} \times N_{\text{connector}}")
    st.latex(r"\text{Total Link Loss} = \text{Fiber Loss} + \text{Splice Loss} + \text{Connector Loss}")
    st.latex(r"P_r = P_t - \text{Total Link Loss}")
    st.latex(r"L_{\max} = \frac{P_t - P_{r,\min} - \text{Fixed Losses}}{\alpha}")

st.caption(
    "Note: This is the simplified link-budget model from the project. "
    "It assumes constant fiber attenuation and does not include bending loss, "
    "aging, temperature effects or an additional safety margin."
)
