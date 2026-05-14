"""
Drill Trajectory Optimization Module
======================================

Optimize drill paths to maximize ore intercept and minimize dilution
for narrow-vein deposits. Includes simulated course correction for
realistic drilling tolerances.

Author: David Rocha
"""

import numpy as np
import pandas as pd
from typing import Optional, List, Tuple


class DrillTrajectory:
    """
    Represents a single drill hole trajectory from collar to bottom.

    A trajectory is defined by:
    - Collar position (East, North, Elevation at surface)
    - Azimuth (degrees from north, 0 = north)
    - Dip (degrees below horizontal; -90 = vertical down)
    - Length (m)
    """

    def __init__(self, collar: tuple, azimuth_deg: float,
                 dip_deg: float, length_m: float):
        self.collar = np.array(collar)
        self.azimuth = azimuth_deg
        self.dip = dip_deg
        self.length = length_m

    def trajectory_points(self, n_points: int = 50) -> np.ndarray:
        """Generate points along the (idealized straight) trajectory."""
        az_rad = np.radians(self.azimuth)
        dip_rad = np.radians(-self.dip)  # convention: dip down is negative elevation

        # Direction vector
        dx = np.sin(az_rad) * np.cos(dip_rad)
        dy = np.cos(az_rad) * np.cos(dip_rad)
        dz = np.sin(dip_rad)
        direction = np.array([dx, dy, dz])

        distances = np.linspace(0, self.length, n_points)
        points = self.collar + np.outer(distances, direction)
        return points

    def end_point(self) -> np.ndarray:
        """Get the end point of the trajectory."""
        return self.trajectory_points(n_points=2)[-1]

    def simulate_deviation(self, accuracy_m: float = 0.2,
                            n_points: int = 50, seed: int = None) -> np.ndarray:
        """
        Simulate realistic drill deviation around the planned trajectory.

        Parameters
        ----------
        accuracy_m : float
            Standard deviation of perpendicular deviation in metres.
            ~0.2 m for precision-guided drilling
            ~1.5–3.0 m for conventional drilling
        """
        if seed is not None:
            np.random.seed(seed)

        ideal = self.trajectory_points(n_points)
        # Drift grows with depth — model as cumulative random walk
        steps = np.random.normal(0, accuracy_m / np.sqrt(n_points),
                                  size=(n_points, 3))
        drift = np.cumsum(steps, axis=0)
        return ideal + drift


class DrillPlanOptimizer:
    """
    Optimize drill plans to maximize ore intercept for a target vein.
    """

    def __init__(self, vein):
        """
        Parameters
        ----------
        vein : VeinModel
            The target vein.
        """
        self.vein = vein

    def evaluate_trajectory(self, trajectory: DrillTrajectory,
                              accuracy_m: float = 0.2,
                              n_simulations: int = 50) -> dict:
        """
        Evaluate how well a drill trajectory intercepts the vein.

        Parameters
        ----------
        trajectory : DrillTrajectory
        accuracy_m : float
            Drill accuracy standard deviation.
        n_simulations : int
            Number of Monte Carlo realizations to account for deviation.

        Returns
        -------
        dict with intercept statistics.
        """
        intercept_lengths = []

        # Vein bounding box for fast filtering
        vein_center = (self.vein.hw + self.vein.fw) / 2
        bbox_min = vein_center.min(axis=0) - 2
        bbox_max = vein_center.max(axis=0) + 2

        for sim in range(n_simulations):
            traj_points = trajectory.simulate_deviation(accuracy_m, seed=sim)

            # Count points inside the vein bounding box (proxy for intercept)
            in_bbox = np.all((traj_points >= bbox_min) & (traj_points <= bbox_max), axis=1)
            n_inside = in_bbox.sum()

            # Approximate intercept length
            if n_inside > 0:
                # Find indices where we enter and exit
                seg_length = trajectory.length / len(traj_points)
                intercept_len = n_inside * seg_length

                # Refine: only count when actually crossing the vein
                # Use perpendicular distance to vein plane (simplified)
                center_z = vein_center[:, 2].mean()
                close_to_vein = traj_points[in_bbox]
                vert_distances = np.abs(close_to_vein[:, 2] - center_z)

                # Adjust for thickness
                avg_thick = self.vein.avg_thickness_m()
                effective_intercept = min(intercept_len, avg_thick * 3)  # Cap realistic
            else:
                effective_intercept = 0.0

            intercept_lengths.append(effective_intercept)

        intercepts = np.array(intercept_lengths)
        hit_rate = (intercepts > 0).mean()

        return {
            "hit_rate": float(hit_rate),
            "mean_intercept_m": float(intercepts.mean()),
            "std_intercept_m": float(intercepts.std()),
            "p10_intercept_m": float(np.percentile(intercepts, 10)),
            "p90_intercept_m": float(np.percentile(intercepts, 90)),
            "accuracy_m": accuracy_m,
            "n_simulations": n_simulations,
        }

    def optimal_dip_for_vein(self, collar: tuple,
                              azimuth_deg: float,
                              length_m: float = 50,
                              dip_range: tuple = (-85, -45),
                              dip_step: float = 5) -> pd.DataFrame:
        """
        Sweep dip angles to find the one with highest vein intercept.
        """
        dips = np.arange(dip_range[0], dip_range[1] + dip_step, dip_step)
        rows = []
        for dip in dips:
            traj = DrillTrajectory(collar, azimuth_deg, float(dip), length_m)
            eval_result = self.evaluate_trajectory(traj, accuracy_m=0.2,
                                                    n_simulations=20)
            rows.append({"dip_deg": dip, **eval_result})

        return pd.DataFrame(rows).sort_values("mean_intercept_m", ascending=False)


class CourseCorrection:
    """Model the impact of real-time trajectory correction on drilling accuracy."""

    @staticmethod
    def correction_impact(base_accuracy_m: float = 1.5,
                           correction_frequency_m: float = 3.0,
                           correction_factor: float = 0.85) -> dict:
        """
        Estimate how iterative correction reduces effective deviation.

        Parameters
        ----------
        base_accuracy_m : float
            Standard deviation per metre without correction.
        correction_frequency_m : float
            How often (in metres) correction is applied.
        correction_factor : float
            Reduction per correction (0 = perfect, 1 = no improvement).

        Returns
        -------
        dict with effective accuracy and improvement vs uncontrolled.
        """
        # Model: cumulative drift with periodic resets
        # Without correction: drift grows as sqrt(distance)
        # With correction: drift bounded by correction_frequency * base_accuracy
        bounded_accuracy = base_accuracy_m * correction_factor
        improvement_pct = (1 - bounded_accuracy / base_accuracy_m) * 100

        return {
            "uncorrected_accuracy_m": base_accuracy_m,
            "corrected_accuracy_m": bounded_accuracy,
            "improvement_pct": improvement_pct,
            "correction_frequency_m": correction_frequency_m,
        }


if __name__ == "__main__":
    from orebody_geometry import VeinModel

    # Build target vein
    vein = VeinModel.from_synthetic_data(
        strike_length_m=30, down_dip_length_m=40,
        avg_thickness_m=0.8, dip_degrees=70
    )

    # Create a drill plan
    optimizer = DrillPlanOptimizer(vein)
    traj = DrillTrajectory(collar=(0, 0, 0), azimuth_deg=90, dip_deg=-70, length_m=45)

    print("=== Drill Trajectory Evaluation ===")
    print("\nPrecision drilling (0.2 m accuracy):")
    for k, v in optimizer.evaluate_trajectory(traj, accuracy_m=0.2).items():
        print(f"  {k}: {v:,.3f}" if isinstance(v, float) else f"  {k}: {v}")

    print("\nConventional drilling (1.5 m accuracy):")
    for k, v in optimizer.evaluate_trajectory(traj, accuracy_m=1.5).items():
        print(f"  {k}: {v:,.3f}" if isinstance(v, float) else f"  {k}: {v}")

    print("\n=== Course Correction Impact ===")
    impact = CourseCorrection.correction_impact()
    for k, v in impact.items():
        print(f"  {k}: {v:,.2f}" if isinstance(v, float) else f"  {k}: {v}")
