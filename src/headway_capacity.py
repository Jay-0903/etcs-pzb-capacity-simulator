import matplotlib.pyplot as plt
import numpy as np
import os

from braking_curves import TRAINS, effective_decel, braking_distance

def calculate_headway(v_kmh, a_eff, t_react, train_len_m, block_len_m, overlap_m=200, t_clear_s=12.0, moving_block=False):
    """
    Minimum safe headway (seconds) between two identical following trains.
    Formula: H = t_sight/react + (s_brake + overlap + block + train_len) / v + t_clear
    """
    v = v_kmh / 3.6  # m/s
    s_brake = braking_distance(v_kmh, a_eff, t_react)
    if moving_block:
        # No fixed block penalty; train tracks tail of preceding train + braking + safety margin
        dist = s_brake + overlap_m + train_len_m
    else:
        dist = s_brake + block_len_m + overlap_m + train_len_m
    return (dist / v) + t_clear_s

def main():
    os.makedirs("plots", exist_ok=True)
    gradient = 0.0  # ‰
    block_lengths = {
        "PZB / Ks (1,500 m blocks)": 1500,
        "ETCS L2 (1,000 m blocks)": 1000,
        "ETCS L2 (Moving Block)": 0,
    }
    train_lengths = {
        "ICE 3 (High-Speed)": 200,
        "Regional EMU (Desiro)": 100,
        "Heavy Freight": 600,
    }

    fig, ax = plt.subplots(figsize=(10, 5.5))
    x = np.arange(len(TRAINS))
    width = 0.25

    print(f"--- Theoretical Corridor Capacity (Trains/Hour/Direction) | Gradient: {gradient:+.1f} ‰ ---")
    for idx, (label, b_len) in enumerate(block_lengths.items()):
        capacities = []
        is_moving = (b_len == 0)
        is_pzb = "PZB" in label

        for name, p in TRAINS.items():
            a_nom = p["a_pzb"] if is_pzb else p["a_etcs"]
            t_react = p["t_react_pzb"] if is_pzb else p["t_react_etcs"]
            a_eff = effective_decel(a_nom, gradient, p["f_p"])

            h_sec = calculate_headway(
                v_kmh=p["v_max_kmh"],
                a_eff=a_eff,
                t_react=t_react,
                train_len_m=train_lengths[name],
                block_len_m=b_len,
                moving_block=is_moving
            )
            tph = 3600.0 / h_sec
            capacities.append(tph)
            print(f"{label:28s} | {name:22s} | Headway: {h_sec:5.1f} s | Capacity: {tph:4.1f} trains/h")

        bars = ax.bar(x + (idx - 1) * width, capacities, width, label=label)
        for bar in bars:
            yval = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, yval + 0.5, f"{yval:.1f}", ha="center", va="bottom", fontsize=8.5)

    ax.set_ylabel("Theoretical Capacity [trains / hour / direction]")
    ax.set_title("Corridor Capacity: PZB/Ks vs. ETCS Level 2 vs. Moving Block", fontsize=12.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(TRAINS.keys())
    ax.legend(loc="upper right")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()

    output_path = "plots/capacity_comparison.png"
    plt.savefig(output_path, dpi=200)
    print(f"\nSaved plot to {output_path}")
    plt.show()

if __name__ == "__main__":
    main()