import numpy as np
import matplotlib.pyplot as plt
import os

# Physical constants
G = 9.81  # m/s^2

# Train profiles: nominal deceleration (m/s^2), max speed (km/h),
# rotating mass factor (f_p), reaction + brake build-up time (s)
TRAINS = {
    "ICE 3 (High-Speed)": {
        "v_max_kmh": 300,
        "a_etcs": 0.90,      # Continuous ETCS L2 service deceleration
        "a_pzb": 0.65,       # Conservative legacy fixed-block assumption
        "f_p": 0.06,
        "t_react_etcs": 2.0, # In-cab DMI + brake build-up
        "t_react_pzb": 4.0,  # Sighting + driver reaction + build-up
        "color": "#d62728"
    },
    "Regional EMU (Desiro)": {
        "v_max_kmh": 160,
        "a_etcs": 0.85,
        "a_pzb": 0.60,
        "f_p": 0.08,
        "t_react_etcs": 2.0,
        "t_react_pzb": 4.0,
        "color": "#1f77b4"
    },
    "Heavy Freight": {
        "v_max_kmh": 100,
        "a_etcs": 0.45,
        "a_pzb": 0.35,
        "f_p": 0.10,
        "t_react_etcs": 3.0,
        "t_react_pzb": 5.5,
        "color": "#2ca02c"
    }
}

def effective_decel(a_nom, gradient_permille, f_p):
    """Effective deceleration accounting for gradient (‰) and rotating mass."""
    # Positive gradient = uphill (helps braking); negative = downhill (hurts braking)
    i = gradient_permille / 1000.0
    return (a_nom + G * i) / (1.0 + f_p)

def braking_distance(v_kmh, a_eff, t_react):
    """Stopping distance (m) from v_kmh including reaction/build-up time."""
    v = v_kmh / 3.6  # m/s
    return v * t_react + (v ** 2) / (2.0 * a_eff)

def braking_curve(v_max_kmh, a_eff, t_react, num_points=200):
    """Returns (distance_to_eoa_m, speed_kmh) arrays working backward from EoA (0 m)."""
    speeds_ms = np.linspace(0, v_max_kmh / 3.6, num_points)
    dist_braking = (speeds_ms ** 2) / (2.0 * a_eff)
    dist_total = dist_braking + speeds_ms * t_react
    return dist_total, speeds_ms * 3.6

def main(gradient_permille=0.0):
    os.makedirs("plots", exist_ok=True)
    plt.figure(figsize=(10, 6))

    print(f"--- Braking Distances at Gradient: {gradient_permille:+.1f} ‰ ---")
    for name, p in TRAINS.items():
        a_etcs_eff = effective_decel(p["a_etcs"], gradient_permille, p["f_p"])
        a_pzb_eff = effective_decel(p["a_pzb"], gradient_permille, p["f_p"])

        s_etcs = braking_distance(p["v_max_kmh"], a_etcs_eff, p["t_react_etcs"])
        s_pzb = braking_distance(p["v_max_kmh"], a_pzb_eff, p["t_react_pzb"])
        reduction = ((s_pzb - s_etcs) / s_pzb) * 100

        print(f"{name:22s} | ETCS L2: {s_etcs:7.1f} m | PZB/Legacy: {s_pzb:7.1f} m | Saving: {reduction:.1f}%")

        # Plot curves approaching End of Authority (x = 0)
        d_etcs, v_etcs = braking_curve(p["v_max_kmh"], a_etcs_eff, p["t_react_etcs"])
        d_pzb, v_pzb = braking_curve(p["v_max_kmh"], a_pzb_eff, p["t_react_pzb"])

        plt.plot(-d_etcs, v_etcs, label=f"{name} – ETCS L2", color=p["color"], linestyle="-", linewidth=2)
        plt.plot(-d_pzb, v_pzb, label=f"{name} – PZB/Legacy", color=p["color"], linestyle="--", alpha=0.65)

    plt.axvline(0, color="black", linestyle=":", linewidth=1.2, label="End of Authority (EoA)")
    plt.title(f"ETCS Level 2 vs. Legacy PZB Braking Curves (Gradient: {gradient_permille:+.1f} ‰)", fontsize=13, fontweight="bold")
    plt.xlabel("Distance to End of Authority [m]")
    plt.ylabel("Speed [km/h]")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.legend(fontsize=8.5, loc="lower left")
    plt.tight_layout()

    output_path = "plots/etcs_vs_pzb_braking_curves.png"
    plt.savefig(output_path, dpi=200)
    print(f"\nSaved plot to {output_path}")
    plt.show()

if __name__ == "__main__":
    main(gradient_permille=0.0)