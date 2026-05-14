"""
ESG & Permitting Analysis Module
==================================

Decision support for small-scale precision mining projects:
- ESG scoring (Environmental, Social, Governance)
- Permitting timeline modelling
- Multi-criteria risk assessment
- Stakeholder mapping

Designed around Canadian regulatory context (federal + provincial),
applicable to small-footprint narrow-vein operations.

Author: David Rocha
"""

import numpy as np
import pandas as pd
from typing import Optional


class ESGScorecard:
    """
    ESG scoring framework for small-footprint mining projects.

    Higher score = stronger ESG performance. Scale 0-100 per dimension.
    """

    # Indicators and their default weights
    ENVIRONMENTAL_INDICATORS = {
        "surface_footprint_ha": {"weight": 0.20, "lower_is_better": True, "benchmark": 50},
        "water_use_m3_t": {"weight": 0.15, "lower_is_better": True, "benchmark": 2.0},
        "ghg_emissions_kgco2e_t": {"weight": 0.15, "lower_is_better": True, "benchmark": 50},
        "waste_rock_ratio": {"weight": 0.20, "lower_is_better": True, "benchmark": 5.0},
        "biodiversity_disturbance": {"weight": 0.15, "lower_is_better": True, "benchmark": 50},
        "reclamation_complexity": {"weight": 0.15, "lower_is_better": True, "benchmark": 50},
    }

    SOCIAL_INDICATORS = {
        "local_employment_pct": {"weight": 0.25, "lower_is_better": False, "benchmark": 60},
        "indigenous_engagement": {"weight": 0.25, "lower_is_better": False, "benchmark": 75},
        "community_acceptance": {"weight": 0.25, "lower_is_better": False, "benchmark": 70},
        "safety_record": {"weight": 0.25, "lower_is_better": False, "benchmark": 80},
    }

    GOVERNANCE_INDICATORS = {
        "regulatory_compliance": {"weight": 0.30, "lower_is_better": False, "benchmark": 90},
        "transparency_reporting": {"weight": 0.25, "lower_is_better": False, "benchmark": 75},
        "board_diversity": {"weight": 0.20, "lower_is_better": False, "benchmark": 50},
        "anti_corruption_policy": {"weight": 0.25, "lower_is_better": False, "benchmark": 90},
    }

    def __init__(self, project_data: dict):
        """
        Parameters
        ----------
        project_data : dict
            Dictionary with values for each indicator.
        """
        self.data = project_data

    def _score_indicator(self, value, lower_is_better: bool, benchmark: float) -> float:
        """Score 0-100 based on value vs benchmark."""
        if value is None:
            return 50  # Neutral default
        ratio = value / benchmark if benchmark > 0 else 0
        if lower_is_better:
            # Lower is better — benchmark is "good enough"
            score = max(0, min(100, 100 * (2 - ratio)))
        else:
            # Higher is better
            score = max(0, min(100, 100 * ratio / 1.0))
        return float(score)

    def environmental_score(self) -> dict:
        """Compute environmental sub-score."""
        scores = {}
        weighted_sum = 0
        for indicator, params in self.ENVIRONMENTAL_INDICATORS.items():
            value = self.data.get(indicator)
            score = self._score_indicator(value, params["lower_is_better"], params["benchmark"])
            scores[indicator] = score
            weighted_sum += score * params["weight"]
        return {"score": weighted_sum, "breakdown": scores}

    def social_score(self) -> dict:
        scores = {}
        weighted_sum = 0
        for indicator, params in self.SOCIAL_INDICATORS.items():
            value = self.data.get(indicator)
            score = self._score_indicator(value, params["lower_is_better"], params["benchmark"])
            scores[indicator] = score
            weighted_sum += score * params["weight"]
        return {"score": weighted_sum, "breakdown": scores}

    def governance_score(self) -> dict:
        scores = {}
        weighted_sum = 0
        for indicator, params in self.GOVERNANCE_INDICATORS.items():
            value = self.data.get(indicator)
            score = self._score_indicator(value, params["lower_is_better"], params["benchmark"])
            scores[indicator] = score
            weighted_sum += score * params["weight"]
        return {"score": weighted_sum, "breakdown": scores}

    def overall_score(self, weights: tuple = (0.50, 0.30, 0.20)) -> dict:
        """Composite ESG score (E=50%, S=30%, G=20% by default)."""
        env = self.environmental_score()
        soc = self.social_score()
        gov = self.governance_score()

        composite = (env["score"] * weights[0] +
                     soc["score"] * weights[1] +
                     gov["score"] * weights[2])

        if composite >= 80:
            rating = "AAA"
        elif composite >= 70:
            rating = "AA"
        elif composite >= 60:
            rating = "A"
        elif composite >= 50:
            rating = "BBB"
        elif composite >= 40:
            rating = "BB"
        else:
            rating = "B or lower"

        return {
            "environmental_score": env["score"],
            "social_score": soc["score"],
            "governance_score": gov["score"],
            "composite_esg_score": composite,
            "rating": rating,
        }


class PermittingTimeline:
    """
    Model permitting timeline for Canadian mining projects.

    Timelines vary dramatically by project scale and jurisdiction.
    Small-footprint precision mining can dramatically reduce permitting
    timelines compared to conventional bulk mining.
    """

    # Typical timelines (months) — public regulatory benchmarks
    TIMELINE_BENCHMARKS = {
        "exploration_permit": {"min": 2, "typical": 4, "max": 8},
        "environmental_assessment_screening": {"min": 6, "typical": 12, "max": 18},
        "environmental_assessment_comprehensive": {"min": 24, "typical": 48, "max": 96},
        "mining_lease": {"min": 3, "typical": 6, "max": 12},
        "water_use_permit": {"min": 2, "typical": 4, "max": 8},
        "indigenous_consultation": {"min": 6, "typical": 12, "max": 36},
        "construction_permit": {"min": 2, "typical": 4, "max": 6},
    }

    def __init__(self, project_scale: str = "small_footprint"):
        """
        Parameters
        ----------
        project_scale : str
            'small_footprint' (precision), 'medium' (conventional), 'large' (bulk).
        """
        self.scale = project_scale

    def expected_timeline(self) -> pd.DataFrame:
        """Build expected permitting timeline."""
        if self.scale == "small_footprint":
            # Smaller footprint = screening EA usually sufficient
            phases = ["exploration_permit", "environmental_assessment_screening",
                      "mining_lease", "water_use_permit",
                      "indigenous_consultation", "construction_permit"]
            duration_key = "min"  # Use minimum estimates for streamlined permitting
        elif self.scale == "medium":
            phases = ["exploration_permit", "environmental_assessment_screening",
                      "mining_lease", "water_use_permit",
                      "indigenous_consultation", "construction_permit"]
            duration_key = "typical"
        else:  # large
            phases = ["exploration_permit", "environmental_assessment_comprehensive",
                      "mining_lease", "water_use_permit",
                      "indigenous_consultation", "construction_permit"]
            duration_key = "typical"

        rows = []
        cumulative = 0
        for phase in phases:
            benchmark = self.TIMELINE_BENCHMARKS[phase]
            duration = benchmark[duration_key]
            rows.append({
                "phase": phase,
                "duration_months": duration,
                "start_month": cumulative,
                "end_month": cumulative + duration,
            })
            cumulative += duration

        return pd.DataFrame(rows)

    def total_months(self) -> int:
        """Total expected permitting duration."""
        return int(self.expected_timeline()["duration_months"].sum())

    def comparison(self) -> pd.DataFrame:
        """Compare permitting timeline across project scales."""
        rows = []
        for scale in ["small_footprint", "medium", "large"]:
            pt = PermittingTimeline(scale)
            rows.append({
                "project_scale": scale,
                "total_months": pt.total_months(),
                "total_years": pt.total_months() / 12,
            })
        return pd.DataFrame(rows)


class RiskAssessment:
    """Multi-criteria risk assessment for mining projects."""

    RISK_CATEGORIES = {
        "geological": ["grade_variability", "vein_continuity", "structural_complexity"],
        "operational": ["dilution_risk", "recovery_uncertainty", "equipment_availability"],
        "regulatory": ["permitting_delay", "policy_change", "tailings_regulation"],
        "social": ["community_opposition", "indigenous_rights", "labor_market"],
        "financial": ["commodity_price", "exchange_rate", "interest_rate"],
        "environmental": ["water_contamination", "biodiversity_impact", "climate_resilience"],
    }

    @staticmethod
    def score_project(risk_data: dict) -> pd.DataFrame:
        """
        Score project risks. Each risk on 1-5 scale (1=low, 5=critical).

        Parameters
        ----------
        risk_data : dict
            {risk_name: score (1-5)}
        """
        rows = []
        for category, risks in RiskAssessment.RISK_CATEGORIES.items():
            for risk in risks:
                score = risk_data.get(risk, 3)  # Default moderate
                rows.append({
                    "category": category,
                    "risk": risk,
                    "score": score,
                    "severity": "low" if score <= 2 else "moderate" if score <= 3
                                else "high" if score <= 4 else "critical",
                })
        return pd.DataFrame(rows)

    @staticmethod
    def category_summary(risk_df: pd.DataFrame) -> pd.DataFrame:
        """Average risk score by category."""
        return (risk_df.groupby("category")["score"]
                .agg(["mean", "max", "count"])
                .reset_index()
                .rename(columns={"mean": "avg_score", "max": "worst_score",
                                  "count": "n_risks"}))


if __name__ == "__main__":
    # Sample small-footprint project
    project = {
        "surface_footprint_ha": 5,
        "water_use_m3_t": 0.5,
        "ghg_emissions_kgco2e_t": 15,
        "waste_rock_ratio": 0.3,
        "biodiversity_disturbance": 15,
        "reclamation_complexity": 20,
        "local_employment_pct": 65,
        "indigenous_engagement": 80,
        "community_acceptance": 75,
        "safety_record": 85,
        "regulatory_compliance": 95,
        "transparency_reporting": 80,
        "board_diversity": 55,
        "anti_corruption_policy": 95,
    }

    print("=== ESG Scorecard ===")
    esg = ESGScorecard(project)
    for k, v in esg.overall_score().items():
        print(f"  {k}: {v:,.1f}" if isinstance(v, float) else f"  {k}: {v}")

    print("\n=== Permitting Timeline (Small-Footprint) ===")
    pt = PermittingTimeline("small_footprint")
    print(pt.expected_timeline().to_string(index=False))
    print(f"\n  Total: {pt.total_months()} months ({pt.total_months()/12:.1f} years)")

    print("\n=== Scale Comparison ===")
    print(pt.comparison().to_string(index=False))

    print("\n=== Risk Assessment ===")
    risks = {"grade_variability": 4, "dilution_risk": 2, "community_opposition": 2,
              "commodity_price": 4, "water_contamination": 2}
    risk_df = RiskAssessment.score_project(risks)
    print(RiskAssessment.category_summary(risk_df).to_string(index=False))
