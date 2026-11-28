import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="PhotonX | Optical Fiber Link Budget", page_icon="光", layout="wide")

st.title("PhotonX – Optical Fiber Link Budget Analysis")
st.write(
    "Enter the optical link parameters below and click **Calculate Transmission**. "
    "Results and graphs will appear only after you submit the form."
)

# All inputs are collected in a form. Streamlit does not run the calculation
# or display results until the user presses the submit button.
with st.form("link_budget_form"):
    st.subheader("Optical Link Input Parameters")

    col1, col2 = st.columns(2)

    with col1:
        pt = st.number_input(
            "Transmitter power, Pt (dBm)",
            min_value=-100.0, max_value=100.0, value=0.0, step=0.5,
            help="Optical power launched by the transmitter."
        )
        alpha = st.number_input(
            "Fiber attenuation, α (dB/km)",
            min_value=0.0, max_value=10.0, value=0.2, step=0.05,
            help="Attenuation per kilometre of optical fiber."
        )
        length = st.number_input(
            "Fiber length, L (km)",
            min_value=0.0, max_value=10000.0, value=20.0, step=1.0
        )
        receiver_sensitivity = st.number_input(
            "Receiver sensitivity (dBm)",
            min_value=-150.0, max_value=50.0, value=-20.0, step=0.5,
            help="Minimum received power required by the receiver."
        )

    with col2:
        splice_loss_each = st.number_input(
            "Loss per splice (dB)",
            min_value=0.0, max_value=20.0, value=0.1, step=0.05
        )
        splice_count = st.number_input(
            "Number of splices",
            min_value=0, max_value=10000, value=4, step=1
        )
        connector_loss_each = st.number_input(
            "Loss per connector (dB)",
            min_value=0.0, max_value=20.0, value=0.5, step=0.05
        )
        connector_count = st.number_input(
            "Number of connectors",
            min_value=0, max_value=10000, value=2, step=1
        )

    submitted = st.form_submit_button(
        "Calculate Transmission",
        type="primary",
        use_container_width=True
    )

if submitted:
    fiber_loss = alpha * length
    total_splice_loss = splice_loss_each * splice_count
    total_connector_loss = connector_loss_each * connector_count
    fixed_losses = total_splice_loss + total_connector_loss
    total_loss = fiber_loss + fixed_losses
    received_power = pt - total_loss

    # Link budget distance: solve Pt - (alpha*L + fixed losses) >= sensitivity.
    available_fiber_loss = pt - receiver_sensitivity - fixed_losses
    if alpha > 0:
        max_distance = available_fiber_loss / alpha
        max_distance_text = f"{max(0.0, max_distance):.2f} km" if max_distance >= 0 else "Not possible"
    else:
        max_distance = float("inf") if available_fiber_loss >= 0 else -float("inf")
        max_distance_text = "Unlimited*" if available_fiber_loss >= 0 else "Not possible"

    transmission_success = received_power >= receiver_sensitivity

    st.divider()
    st.subheader("Transmission Result")

    if transmission_success:
        st.success(
            f"TRANSMISSION SUCCESSFUL — Received power ({received_power:.2f} dBm) "
            f"meets the receiver sensitivity ({receiver_sensitivity:.2f} dBm)."
        )
    else:
        st.error(
            f"TRANSMISSION UNSUCCESSFUL — Received power ({received_power:.2f} dBm) "
            f"is below the receiver sensitivity ({receiver_sensitivity:.2f} dBm)."
        )

    st.subheader("Calculated Link Budget")
    m1, m2, m3 = st.columns(3)
    m1.metric("Fiber loss", f"{fiber_loss:.2f} dB")
    m2.metric("Total splice loss", f"{total_splice_loss:.2f} dB")
    m3.metric("Total connector loss", f"{total_connector_loss:.2f} dB")

    m4, m5, m6 = st.columns(3)
    m4.metric("Total link loss", f"{total_loss:.2f} dB")
    m5.metric("Received optical power", f"{received_power:.2f} dBm")
    m6.metric("Maximum transmission distance", max_distance_text)

    st.caption(
        f"Power margin = Received power − Receiver sensitivity = "
        f"{received_power - receiver_sensitivity:.2f} dB."
    )

    st.subheader("Loss Breakdown")
    fig_loss, ax_loss = plt.subplots(figsize=(8, 3.5))
    categories = ["Fiber loss", "Splice loss", "Connector loss"]
    values = [fiber_loss, total_splice_loss, total_connector_loss]
    bars = ax_loss.bar(categories, values)
    ax_loss.set_ylabel("Loss (dB)")
    ax_loss.set_title("Optical Link Loss Components")
    ax_loss.grid(axis="y", alpha=0.25)
    ax_loss.bar_label(bars, fmt="%.2f dB", padding=3)
    fig_loss.tight_layout()
    st.pyplot(fig_loss)
    plt.close(fig_loss)

    st.subheader("Received Power vs Fiber Length")
    lengths = np.linspace(0, max(length * 1.5, 1), 150)
    powers = pt - (alpha * lengths + fixed_losses)
    fig1, ax1 = plt.subplots(figsize=(8, 4))
    ax1.plot(lengths, powers, label="Received power")
    ax1.axhline(receiver_sensitivity, linestyle="--", label="Receiver sensitivity")
    ax1.axvline(length, linestyle=":", label=f"Entered length = {length:g} km")
    ax1.scatter([length], [received_power], zorder=3, label=f"Your result = {received_power:.2f} dBm")
    ax1.set_xlabel("Fiber length (km)")
    ax1.set_ylabel("Received power (dBm)")
    ax1.set_title("Received Power vs Fiber Length")
    ax1.grid(True, alpha=0.25)
    ax1.legend()
    fig1.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)

    st.subheader("Effect of Fiber Attenuation")
    attenuation_values = [0.1, 0.2, 0.3, 0.5]
    plot_lengths = np.linspace(0, max(length * 1.5, 1), 150)
    fig2, ax2 = plt.subplots(figsize=(8, 4))
    for attenuation in attenuation_values:
        plot_power = pt - (attenuation * plot_lengths + fixed_losses)
        ax2.plot(plot_lengths, plot_power, label=f"α = {attenuation} dB/km")
    ax2.axhline(receiver_sensitivity, linestyle="--", color="black", label="Receiver sensitivity")
    ax2.set_xlabel("Fiber length (km)")
    ax2.set_ylabel("Received power (dBm)")
    ax2.set_title("Received Power for Different Attenuation Values")
    ax2.grid(True, alpha=0.25)
    ax2.legend()
    fig2.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

    st.subheader("Maximum Distance vs Fiber Attenuation")
    attenuation_range = np.arange(0.1, 0.501, 0.05)
    if available_fiber_loss >= 0:
        distances = available_fiber_loss / attenuation_range
        fig3, ax3 = plt.subplots(figsize=(8, 4))
        ax3.plot(attenuation_range, distances, marker="o")
        ax3.set_xlabel("Fiber attenuation (dB/km)")
        ax3.set_ylabel("Maximum transmission distance (km)")
        ax3.set_title("Maximum Distance vs Attenuation")
        ax3.grid(True, alpha=0.25)
        fig3.tight_layout()
        st.pyplot(fig3)
        plt.close(fig3)
    else:
        st.warning(
            "Maximum distance cannot be achieved with the entered transmitter power, "
            "receiver sensitivity, splice losses and connector losses. Reduce fixed losses "
            "or increase transmitter power."
        )

    with st.expander("Formulas used"):
        st.latex(r"\\text{Fiber loss} = \\alpha \\times L")
        st.latex(r"\\text{Splice loss} = \\text{loss per splice} \\times \\text{number of splices}")
        st.latex(r"\\text{Connector loss} = \\text{loss per connector} \\times \\text{number of connectors}")
        st.latex(r"\\text{Total loss} = \\text{Fiber loss} + \\text{Splice loss} + \\text{Connector loss}")
        st.latex(r"P_r = P_t - \\text{Total loss}")
        st.latex(r"L_{max} = \\frac{P_t-P_{r,min}-\\text{fixed losses}}{\\alpha}")

    st.info(
        "*Unlimited maximum distance is shown when attenuation is zero and fixed losses "
        "still satisfy the receiver sensitivity. This is an ideal simplified model."
    )

st.caption(
    "Note: This is a simplified link-budget model. It does not include bending losses, "
    "aging, temperature effects, or an engineering safety margin."
)
