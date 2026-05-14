# ⛏️ Narrow-Vein Mining Analytics

> A Python toolkit for data-driven analysis of narrow-vein mineral deposits — orebody geometry modelling, drill trajectory optimization, ore recovery simulation, and project economics for precision mining.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Made with Jupyter](https://img.shields.io/badge/Made%20with-Jupyter-orange.svg)](https://jupyter.org/)

---

## Overview

Narrow-vein deposits — gold, silver, copper, and critical minerals concentrated in thin, steeply-dipping veins — are increasingly important for North American critical mineral supply but are notoriously difficult to mine economically using conventional methods. This toolkit demonstrates a **data-fluent approach to narrow-vein analysis**: from orebody geometry modelling to drill trajectory optimization to project-level economics.

**The opportunity:** Precision mining technologies (real-time orebody imaging, AI-driven course correction, robotics-targeted extraction) are emerging as a low-CAPEX, low-impact alternative to conventional underground methods for narrow-vein deposits. This toolkit explores the data foundations underpinning that approach.

**Built from real-world experience:** This project draws on a B.Eng. in Geological Engineering (UNAM, Mexico), 13+ geothermal prospects characterized for SENER/CFE (Mexico), regulatory permitting expertise across multi-stakeholder mining projects, and Big Data analytics training (Lambton College).

## What This Toolkit Demonstrates

This is **not a clone of any commercial mining tool** — it's a methodology showcase demonstrating data fluency in the narrow-vein mining domain. It illustrates the analytical building blocks that underpin modern precision mining approaches:

| Module | What It Demonstrates |
|--------|----------------------|
| **Orebody Geometry** | Building 3D vein models from interface contact points |
| **Drill Trajectory Optimization** | Computing optimal drill paths to maximize recovery vs dilution |
| **Recovery vs Dilution** | Simulation framework for comparing extraction scenarios |
| **EM Survey Synthetic Data** | Forward modelling for understanding EM-based subsurface imaging |
| **Project Economics** | NPV/IRR comparison: precision mining vs conventional |
| **Permitting & ESG** | Decision support for small-footprint mining proposals |

## Why This Matters for Critical Minerals

- Canada's **Critical Minerals Strategy** targets domestic production of lithium, copper, nickel, zinc, and rare earths
- Many of these occur in narrow-vein or vein-hosted deposits historically considered uneconomic
- Precision mining can reduce **CAPEX by 60–70%** and **waste by 95%** vs conventional underground methods (industry case studies)
- Faster permitting timelines and smaller surface footprint align with Indigenous consultation and ESG requirements

## Modules

| Module | Description | Key Methods |
|--------|-------------|-------------|
| `orebody_geometry.py` | Build 3D vein models from interface contact points; compute volume, dip, strike, continuity | Surface interpolation, geometric statistics |
| `drill_trajectory.py` | Optimize drill paths to maximize ore intercept; simulate course correction | Constrained optimization, geometric collision |
| `recovery_simulator.py` | Compare ore recovery / dilution under different extraction scenarios | Monte Carlo, scenario analysis |
| `em_survey_model.py` | Synthetic EM forward modelling for subsurface imaging conceptual analysis | Simplified EM physics, signal processing |
| `mining_economics.py` | NPV/IRR for precision vs conventional mining; CAPEX/OPEX comparison | DCF, sensitivity analysis |
| `esg_permitting.py` | ESG scoring and permitting timeline modelling for small-scale operations | Multi-criteria scoring, risk assessment |

## How to Run

```bash
git clone https://github.com/DavidRochaR/narrow-vein-mining-analytics.git
cd narrow-vein-mining-analytics

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
jupyter notebook notebooks/
```

### Quick Start
```python
from src.orebody_geometry import VeinModel
from src.recovery_simulator import RecoveryScenario
from src.mining_economics import PrecisionMiningProject

# Build a vein model from synthetic interface points
vein = VeinModel.from_synthetic_data(
    strike_length_m=30, down_dip_length_m=40,
    avg_thickness_m=0.8, dip_degrees=70
)
print(f"Vein volume: {vein.volume_m3():,.0f} m³")
print(f"Estimated tonnage: {vein.tonnage_tonnes():,.0f} t")

# Simulate recovery under different drill plans
scenario_precision = RecoveryScenario(vein, method="precision", drill_accuracy_m=0.2)
scenario_conventional = RecoveryScenario(vein, method="conventional", drill_accuracy_m=1.5)
print(f"Precision recovery: {scenario_precision.recovery_pct():.1%}")
print(f"Conventional recovery: {scenario_conventional.recovery_pct():.1%}")

# Project-level economics
project = PrecisionMiningProject(
    ore_tonnes=810_000, grade_g_t=10.0,
    metal_price_usd_oz=2000, milling_cost_usd_t=30
)
print(project.summary())
```

## Project Structure

```
narrow-vein-mining-analytics/
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
├── notebooks/
│   ├── 01_orebody_geometry_modelling.ipynb
│   ├── 02_drill_trajectory_optimization.ipynb
│   ├── 03_recovery_vs_dilution.ipynb
│   ├── 04_em_survey_synthetic.ipynb
│   ├── 05_mining_economics_comparison.ipynb
│   └── 06_esg_permitting_analysis.ipynb
├── src/
│   ├── __init__.py
│   ├── orebody_geometry.py
│   ├── drill_trajectory.py
│   ├── recovery_simulator.py
│   ├── em_survey_model.py
│   ├── mining_economics.py
│   └── esg_permitting.py
├── data/
│   ├── sample_vein_points.csv
│   ├── sample_drill_log.csv
│   └── README.md
├── images/
├── docs/
│   └── methodology.md
└── tests/
    └── test_orebody_geometry.py
```

## Notebooks

| # | Notebook | Description |
|---|----------|-------------|
| 01 | [Orebody Geometry](notebooks/01_orebody_geometry_modelling.ipynb) | Build 3D vein models from interface contact points |
| 02 | [Drill Trajectory](notebooks/02_drill_trajectory_optimization.ipynb) | Optimize drill paths for maximum ore intercept |
| 03 | [Recovery vs Dilution](notebooks/03_recovery_vs_dilution.ipynb) | Compare extraction scenarios — precision vs conventional |
| 04 | [EM Survey](notebooks/04_em_survey_synthetic.ipynb) | Synthetic EM forward modelling for subsurface imaging |
| 05 | [Mining Economics](notebooks/05_mining_economics_comparison.ipynb) | NPV/IRR — precision mining vs underground long-hole |
| 06 | [ESG & Permitting](notebooks/06_esg_permitting_analysis.ipynb) | ESG scoring and permitting timeline modelling |

## Tech Stack

`Python` `NumPy` `SciPy` `Pandas` `Scikit-learn`
`Matplotlib` `Plotly` `Seaborn` `Jupyter`

## Domain Context

### Narrow-Vein Mining Challenges
- **Steep dip angles** (60°–90°) — challenging for conventional bulk methods
- **Thin ore zones** (<1 m thickness) — high dilution risk
- **Discontinuous mineralization** — difficult to predict from sparse drill data
- **Capital intensity** of conventional underground development

### Conventional Methods
- **Open Pit:** High strip ratio, large surface footprint
- **Underground Long Hole:** Significant lateral and vertical development costs
- **Drift-and-Fill:** Low productivity for narrow veins

### Precision / Surgical Mining Approach
- **Small footprint** — pad-based operations from surface
- **Low CAPEX** — uses conventional drilling equipment with smart tooling
- **Faster permitting** — minimal disturbance compared to bulk mining
- **High recovery, low dilution** — real-time orebody imaging guides extraction

This toolkit explores the analytical methods that support such approaches: how to build accurate orebody models, optimize drill trajectories, and quantify the economic and ESG advantages.

## Methodology References

- IPCC mining and minerals chapters
- Canadian Mining Innovation Council (CMIC) publications
- CIM Mineral Resource & Reserve Best Practice Guidelines
- Industry case studies on narrow-vein deposit recovery
- Public literature on borehole EM surveying and orebody delineation

## Critical Note on Scope

This repository is a **methodology and data fluency demonstration**, not a reverse-engineering of any commercial product. All algorithms use publicly documented mining engineering principles and synthetic data. No proprietary intellectual property is referenced or replicated.

## Roadmap

- [x] Core orebody geometry from contact points
- [x] Drill trajectory optimization framework
- [x] Recovery/dilution simulation
- [x] EM forward model (educational)
- [x] Precision vs conventional economics
- [x] ESG / permitting decision support
- [ ] Geomechanical stability analysis
- [ ] Integration with public drillhole databases
- [ ] Streamlit dashboard for project screening

## Author

**David Rocha** — Geological Engineer & Renewable Energy PM | Big Data & AI
📍 Ontario, Canada
🔗 [LinkedIn](https://www.linkedin.com/in/davidrochar/) | [GitHub](https://github.com/DavidRochaR)

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
