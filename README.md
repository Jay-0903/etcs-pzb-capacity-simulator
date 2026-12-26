
# ETCS Level 2 vs. Legacy PZB Capacity Simulator

An interactive Python & Streamlit engineering tool comparing braking curves, minimum safe headways, and theoretical corridor capacity across **Legacy PZB 90 / Ks**, **ETCS Level 2 (Fixed Block)**, and **ETCS Level 2 (Moving Block)**—modeled on **ERA Subset-026** longitudinal deceleration principles.

## Key Results (Flat Gradient, 0.0 ‰)
| Train Profile | Operating Speed | PZB/Ks Braking Distance | ETCS L2 Braking Distance | PZB/Ks Capacity | ETCS L2 Capacity | Moving Block Capacity |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **ICE 3 (High-Speed)** | 300 km/h | 5,996 m | 4,256 m (-29.0%) | 33.7 trains/h | 45.1 trains/h (+33.6%) | 53.0 trains/h |
| **Regional EMU (Desiro)** | 160 km/h | 1,927 m | 1,329 m (-31.0%) | 37.3 trains/h | 50.4 trains/h (+35.1%) | 73.5 trains/h |
| **Heavy Freight** | 100 km/h | 1,332 m | 1,006 m (-24.5%) | 25.0 trains/h | 31.6 trains/h (+26.4%) | 46.3 trains/h |

## Project Structure
- `docs/01_pzb_vs_etcs_summary.md` — Architecture & German terminology comparison (*Fahrerlaubnis*, *Bremskurven*, *Gleismagnete*, *RBC*)
- `src/braking_curves.py` — Deceleration physics accounting for gradient ($i$ in ‰), rotating mass factor ($f_p$), and reaction/build-up times
- `src/headway_capacity.py` — Minimum safe headway & theoretical throughput calculations
- `src/app.py` — Interactive Streamlit dashboard
- `plots/` — Exported publication-ready charts

## How to Run Locally
```bash
pip install -r requirements.txt
streamlit run src/app.py
```

## Visuals
![Braking Curves](plots/etcs_vs_pzb_braking_curves.png)
![Capacity Comparison](plots/capacity_comparison.png)
