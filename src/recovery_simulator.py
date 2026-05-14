"""
Recovery vs Dilution Simulator
================================

Monte Carlo simulation comparing ore recovery and dilution under
different drilling/extraction scenarios (precision vs conventional).

Author: David Rocha
"""

import numpy as np
import pandas as pd
from typing import Optional


class RecoveryScenario:
    """
    Simulate ore recovery and dilution for a given extraction approach.

    The core insight: extraction outcomes depend on how accurately the
    production drill follows the true orebody geometry. Higher accuracy
    means more ore recovered and less waste rock diluting the product.
    """

    # Method presets — drill accuracy in metres
    METHOD_PRESETS = {
        "precision": {
            "drill_accuracy_m": 0.2,
            "description": "Real-time guidance with course correction",
            "typical_recovery_range": (0.78, 0.90),
        },
        "guided": {
            "drill_accuracy_m": 0.5,
            "description": "Modern directional drilling with periodic surveys",
            "typical_recovery_range": (0.65, 0.78),
        },
        "conventional": {
            "drill_accuracy_m": 1.5,
            "description": "Conventional drilling, infrequent surveys",
            "typical_recovery_range": (0.50, 0.65),
        },
        "bulk": {
            "drill_accuracy_m": 3.0,
            "description": "Bulk mining (e.g. long-hole stoping)",
            "typical_recovery_range": (0.55, 0.75),
        },
    }

    def __init__(self, vein, method: str = "precision",
                 drill_accuracy_m: float = None,
                 production_hole_diameter_m: float = 0.5,
                 n_production_holes: int = None):
        """
        Parameters
        ----------
        vein : VeinModel
            Target vein from orebody_geometry.
        method : str
            'precision', 'guided', 'conventional', or 'bulk'.
        drill_accuracy_m : float, optional
            Override the preset accuracy.
        production_hole_diameter_m : float
            Diameter of production drill (default 0.5 m for large-diameter).
        n_production_holes : int, optional
            Number of production holes (auto-calculated if None).
        """
        self.vein = vein
        self.method = method

        if method in self.METHOD_PRESETS:
            preset = self.METHOD_PRESETS[method]
            self.drill_accuracy = drill_accuracy_m or preset["drill_accuracy_m"]
            self.description = preset["description"]
        else:
            self.drill_accuracy = drill_accuracy_m or 1.0
            self.description = "Custom method"

        self.hole_diameter = production_hole_diameter_m

        # Auto-calculate number of production holes for full strike coverage
        if n_production_holes is None:
            self.n_holes = max(1, int(np.ceil(self.vein.strike_length_m() /
                                                (self.hole_diameter * 1.5))))
        else:
            self.n_holes = n_production_holes

    def simulate(self, n_simulations: int = 1000, seed: int = 42) -> pd.DataFrame:
        """
        Run Monte Carlo simulation of extraction outcomes.

        For each simulation, perturb the planned trajectory by drill_accuracy
        and compute what fraction of the vein is recovered vs missed,
        and how much waste rock is mined alongside the ore.
        """
        np.random.seed(seed)

        avg_thickness = self.vein.avg_thickness_m()
        vein_volume = self.vein.volume_m3()

        rows = []
        for sim in range(n_simulations):
            # Per-hole deviation (perpendicular to vein plane, in metres)
            # Modelled as Gaussian centered on planned trajectory
            deviations = np.abs(np.random.normal(0, self.drill_accuracy, self.n_holes))

            # Per-hole recovery: if deviation > thickness/2, partial miss
            # Simplified geometric model
            recoveries = np.clip(1 - (deviations / (avg_thickness / 2)), 0, 1)

            # Dilution: any hole that overshoots brings waste rock
            # Modelled proportional to deviation when deviation > thickness/2
            dilutions = np.clip((deviations - avg_thickness / 2) / avg_thickness, 0, 2)

            avg_recovery = recoveries.mean()
            avg_dilution = dilutions.mean()

            # Mass balance
            ore_recovered = self.vein.tonnage_tonnes() * avg_recovery
            waste_diluted = ore_recovered * avg_dilution
            total_mined = ore_recovered + waste_diluted
            mill_feed_grade_dilution_factor = ore_recovered / total_mined if total_mined > 0 else 0

            rows.append({
                "simulation": sim + 1,
                "recovery_pct": avg_recovery * 100,
                "dilution_pct": avg_dilution * 100,
                "ore_recovered_t": ore_recovered,
                "waste_diluted_t": waste_diluted,
                "total_mined_t": total_mined,
                "grade_dilution_factor": mill_feed_grade_dilution_factor,
            })

        return pd.DataFrame(rows)

    def recovery_pct(self) -> float:
        """Convenience: expected recovery percentage (median)."""
        sim = self.simulate(n_simulations=200)
        return float(sim["recovery_pct"].median() / 100)

    def dilution_pct(self) -> float:
        """Convenience: expected dilution percentage (median)."""
        sim = self.simulate(n_simulations=200)
        return float(sim["dilution_pct"].median() / 100)

    def statistics(self, n_simulations: int = 1000) -> dict:
        """Summary statistics from Monte Carlo simulation."""
        sim = self.simulate(n_simulations=n_simulations)
        return {
            "method": self.method,
            "description": self.description,
            "drill_accuracy_m": self.drill_accuracy,
            "n_production_holes": self.n_holes,
            "recovery_p10_pct": float(np.percentile(sim["recovery_pct"], 10)),
            "recovery_p50_pct": float(np.percentile(sim["recovery_pct"], 50)),
            "recovery_p90_pct": float(np.percentile(sim["recovery_pct"], 90)),
            "dilution_p10_pct": float(np.percentile(sim["dilution_pct"], 10)),
            "dilution_p50_pct": float(np.percentile(sim["dilution_pct"], 50)),
            "dilution_p90_pct": float(np.percentile(sim["dilution_pct"], 90)),
            "ore_recovered_p50_t": float(np.percentile(sim["ore_recovered_t"], 50)),
            "waste_diluted_p50_t": float(np.percentile(sim["waste_diluted_t"], 50)),
        }


class ScenarioComparison:
    """Compare recovery / dilution across multiple extraction methods."""

    @staticmethod
    def compare_methods(vein, methods: list = None,
                         n_simulations: int = 500) -> pd.DataFrame:
        """
        Side-by-side comparison of methods on the same vein.

        Returns
        -------
        pd.DataFrame with key metrics per method.
        """
        if methods is None:
            methods = ["precision", "guided", "conventional", "bulk"]

        rows = []
        for method in methods:
            scenario = RecoveryScenario(vein, method=method)
            stats = scenario.statistics(n_simulations=n_simulations)
            rows.append(stats)

        return pd.DataFrame(rows)


if __name__ == "__main__":
    from orebody_geometry import VeinModel

    # Build test vein
    vein = VeinModel.from_synthetic_data(
        strike_length_m=30, down_dip_length_m=40,
        avg_thickness_m=0.8, dip_degrees=70
    )

    print("=== Scenario: Precision Method ===")
    s_precision = RecoveryScenario(vein, method="precision")
    for k, v in s_precision.statistics().items():
        print(f"  {k}: {v:,.2f}" if isinstance(v, float) else f"  {k}: {v}")

    print("\n=== Method Comparison ===")
    comp = ScenarioComparison.compare_methods(vein)
    print(comp[["method", "drill_accuracy_m", "recovery_p50_pct",
                 "dilution_p50_pct", "ore_recovered_p50_t"]].to_string(index=False))
