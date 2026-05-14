# Methodology

## Scope

This toolkit demonstrates analytical methods relevant to narrow-vein mining,
specifically the data foundations underpinning precision (small-footprint)
mining approaches. It is a **methodology demonstration** — not a substitute
for commercial mining software or proprietary tooling.

## Modules

### 1. Orebody Geometry (`orebody_geometry.py`)
Builds 3D vein models from interface contact points. Computes:
- Volume and tonnage estimates
- Average thickness and thickness statistics (P10, P50, P90)
- Strike length, down-dip extent, dip angle
- Continuity classification based on thickness coefficient of variation

**Inputs:** Pairs of hanging-wall and foot-wall contact points (E, N, Elev)
**Outputs:** `VeinModel` object with geometric and tonnage properties

### 2. Drill Trajectory (`drill_trajectory.py`)
Plans and evaluates drill trajectories for narrow-vein targets.
Includes Monte Carlo simulation of drilling deviation to assess
the impact of accuracy on intercept probability.

**Key concepts:**
- Trajectory parameterized by collar, azimuth, dip, length
- Realistic deviation modeled as cumulative random walk
- Precision tools achieve ~0.2 m accuracy; conventional ~1.5-3.0 m

### 3. Recovery Simulator (`recovery_simulator.py`)
Compares recovery and dilution across extraction methods:
- **Precision** (0.2 m accuracy): 78-90% recovery
- **Guided** (0.5 m): 65-78% recovery
- **Conventional** (1.5 m): 50-65% recovery
- **Bulk** (3.0 m): 55-75% recovery with high dilution

Monte Carlo simulation captures the probability distribution of outcomes.

### 4. EM Survey Model (`em_survey_model.py`)
Educational forward model for electromagnetic subsurface imaging:
- Conductivity contrasts between ore and host rock drive EM response
- Skin depth, response amplitude, and signal-to-noise ratio modelled
- Useful for understanding the physics behind borehole EM probes

**Note:** This is a simplified teaching model. Real EM inversion uses
proprietary algorithms or open-source frameworks like SimPEG.

### 5. Mining Economics (`mining_economics.py`)
DCF analysis comparing precision vs conventional methods:
- NPV, IRR, payback period
- Sensitivity analysis on metal price, recovery, CAPEX
- All-in sustaining cost (AISC) per ounce

Default reference values from public narrow-vein gold case studies.

### 6. ESG & Permitting (`esg_permitting.py`)
Decision support for small-footprint operations:
- Environmental, Social, Governance scorecard
- Permitting timeline modelling (Canadian context)
- Multi-criteria risk assessment

## Key Assumptions

1. **Synthetic data** — all examples use generated data; production use requires
   integration with actual drill databases and survey results.
2. **Simplified physics** — EM and geometric models are educational approximations.
3. **Public benchmarks** — economic figures derived from publicly disclosed
   case studies on narrow-vein deposits.
4. **Canadian regulatory context** — permitting timelines reflect federal/provincial
   processes; other jurisdictions will differ.

## What This Toolkit Is Not

- Not a replacement for Leapfrog, Datamine, or other commercial 3D modelling
- Not an inversion package (use SimPEG for that)
- Not a substitute for qualified person (QP) NI 43-101 reporting
- Not a clone or simulation of any commercial mining technology vendor's tools
