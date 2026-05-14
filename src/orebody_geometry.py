"""
Orebody Geometry Module
=========================

3D vein model construction from interface contact points.
Computes volume, dip, strike, continuity statistics for narrow-vein deposits.

Author: David Rocha
"""

import numpy as np
import pandas as pd
from typing import Optional, List, Tuple


class VeinModel:
    """
    3D narrow-vein orebody model built from interface contact points.

    The model represents a tabular vein deposit by:
    - Hanging-wall and foot-wall contact points (East, North, Elevation)
    - Strike, dip, and average thickness
    - Volume and tonnage estimates
    """

    def __init__(self, hangingwall_points: np.ndarray,
                 footwall_points: np.ndarray,
                 density_t_m3: float = 2.7):
        """
        Parameters
        ----------
        hangingwall_points : np.ndarray
            Array of (East, North, Elevation) for hanging-wall contact, shape (n, 3).
        footwall_points : np.ndarray
            Array of (East, North, Elevation) for foot-wall contact, shape (n, 3).
        density_t_m3 : float
            Bulk density (tonnes per cubic metre). Default 2.7 for typical hard rock.
        """
        self.hw = np.asarray(hangingwall_points)
        self.fw = np.asarray(footwall_points)
        self.density = density_t_m3

        if self.hw.shape != self.fw.shape:
            raise ValueError("HW and FW point arrays must have the same shape")
        if self.hw.shape[1] != 3:
            raise ValueError("Points must be (East, North, Elevation) — 3 columns")

    @classmethod
    def from_synthetic_data(cls, strike_length_m: float = 30,
                             down_dip_length_m: float = 40,
                             avg_thickness_m: float = 0.8,
                             thickness_variation: float = 0.2,
                             dip_degrees: float = 70,
                             strike_degrees: float = 0,
                             n_points_strike: int = 8,
                             n_points_dip: int = 10,
                             seed: int = 42) -> "VeinModel":
        """
        Generate a synthetic narrow-vein dataset.

        Models a vein with specified geometry plus realistic geological variation.
        """
        np.random.seed(seed)

        dip_rad = np.radians(dip_degrees)
        strike_rad = np.radians(strike_degrees)

        # Build grid in (strike, dip-distance) coordinates
        strike_pos = np.linspace(0, strike_length_m, n_points_strike)
        dip_pos = np.linspace(0, down_dip_length_m, n_points_dip)
        ss, dd = np.meshgrid(strike_pos, dip_pos)

        # Add geological undulation
        undulation = 0.3 * np.sin(2 * np.pi * ss / strike_length_m) + \
                      0.2 * np.sin(2 * np.pi * dd / down_dip_length_m)

        # Convert to East/North/Elevation
        east = ss * np.cos(strike_rad) + dd * np.sin(dip_rad) * np.cos(strike_rad + np.pi/2)
        north = ss * np.sin(strike_rad) + dd * np.sin(dip_rad) * np.sin(strike_rad + np.pi/2)
        elev = -dd * np.cos(dip_rad)  # Negative — going down

        # Add per-point thickness variation
        thickness = avg_thickness_m + thickness_variation * \
                     np.random.randn(*ss.shape)
        thickness = np.maximum(thickness, 0.1)  # Min thickness

        # HW and FW points (offset perpendicular to vein by ±thickness/2)
        # Simplified: offset purely in horizontal direction
        n_pts = ss.size
        hw_points = np.column_stack([
            east.ravel() + thickness.ravel() / 2,
            north.ravel() + undulation.ravel() * 0.3,
            elev.ravel()
        ])
        fw_points = np.column_stack([
            east.ravel() - thickness.ravel() / 2,
            north.ravel() + undulation.ravel() * 0.3,
            elev.ravel()
        ])

        return cls(hw_points, fw_points)

    @property
    def n_contact_points(self) -> int:
        return len(self.hw)

    def avg_thickness_m(self) -> float:
        """Average vein thickness across contact pairs."""
        diffs = self.hw - self.fw
        thicknesses = np.linalg.norm(diffs, axis=1)
        return float(np.mean(thicknesses))

    def thickness_stats(self) -> dict:
        """Thickness statistics."""
        diffs = self.hw - self.fw
        thicknesses = np.linalg.norm(diffs, axis=1)
        return {
            "mean_m": float(np.mean(thicknesses)),
            "min_m": float(np.min(thicknesses)),
            "max_m": float(np.max(thicknesses)),
            "std_m": float(np.std(thicknesses)),
            "median_m": float(np.median(thicknesses)),
            "p10_m": float(np.percentile(thicknesses, 10)),
            "p90_m": float(np.percentile(thicknesses, 90)),
        }

    def strike_length_m(self) -> float:
        """Estimate strike length (longest horizontal extent)."""
        center = (self.hw + self.fw) / 2
        east_range = center[:, 0].max() - center[:, 0].min()
        north_range = center[:, 1].max() - center[:, 1].min()
        return float(max(east_range, north_range))

    def down_dip_length_m(self) -> float:
        """Estimate down-dip extent (vertical range)."""
        center = (self.hw + self.fw) / 2
        return float(center[:, 2].max() - center[:, 2].min())

    def dip_angle_degrees(self) -> float:
        """Estimate average dip angle from contact point spread."""
        center = (self.hw + self.fw) / 2
        # Vertical / horizontal ratio
        vert_range = center[:, 2].max() - center[:, 2].min()
        horiz_range = np.sqrt(
            (center[:, 0].max() - center[:, 0].min()) ** 2 +
            (center[:, 1].max() - center[:, 1].min()) ** 2
        )
        if horiz_range == 0:
            return 90.0
        return float(np.degrees(np.arctan(vert_range / horiz_range)))

    def volume_m3(self) -> float:
        """
        Estimate vein volume.

        Approximation: strike_length × down_dip × avg_thickness
        """
        return self.strike_length_m() * self.down_dip_length_m() * self.avg_thickness_m()

    def tonnage_tonnes(self) -> float:
        """Estimated tonnage = volume × density."""
        return self.volume_m3() * self.density

    def contained_metal(self, grade_g_t: float, metal: str = "Au") -> dict:
        """
        Calculate contained metal at given grade.

        Parameters
        ----------
        grade_g_t : float
            Average grade (grams per tonne).
        metal : str
            Metal symbol (Au, Ag, Cu, etc.) — affects unit conversion.
        """
        tonnage = self.tonnage_tonnes()
        contained_g = tonnage * grade_g_t
        contained_oz = contained_g / 31.1035  # troy ounces

        return {
            "tonnage_t": tonnage,
            "grade_g_t": grade_g_t,
            "metal": metal,
            "contained_grams": contained_g,
            "contained_kg": contained_g / 1000,
            "contained_oz_troy": contained_oz,
        }

    def to_dataframe(self) -> pd.DataFrame:
        """Export contact points as DataFrame."""
        rows = []
        for i in range(self.n_contact_points):
            rows.append({
                "point_id": i, "side": "HW",
                "east": self.hw[i, 0], "north": self.hw[i, 1], "elev": self.hw[i, 2],
            })
            rows.append({
                "point_id": i, "side": "FW",
                "east": self.fw[i, 0], "north": self.fw[i, 1], "elev": self.fw[i, 2],
            })
        return pd.DataFrame(rows)

    def summary(self) -> dict:
        """Complete vein model summary."""
        return {
            "n_contact_points": self.n_contact_points,
            "strike_length_m": self.strike_length_m(),
            "down_dip_length_m": self.down_dip_length_m(),
            "avg_thickness_m": self.avg_thickness_m(),
            "estimated_dip_degrees": self.dip_angle_degrees(),
            "volume_m3": self.volume_m3(),
            "tonnage_tonnes": self.tonnage_tonnes(),
            "density_t_m3": self.density,
        }


class VeinContinuity:
    """Analyze vein continuity and identify potential offsets."""

    @staticmethod
    def continuity_score(vein: VeinModel) -> dict:
        """
        Quantify orebody continuity from thickness variance and contact smoothness.

        Returns
        -------
        dict with continuity metrics.
        """
        thickness_stats = vein.thickness_stats()
        cv = thickness_stats["std_m"] / thickness_stats["mean_m"]  # coefficient of variation

        # Score: lower CV = more continuous
        if cv < 0.15:
            classification = "Highly continuous"
            score = 0.9
        elif cv < 0.30:
            classification = "Moderately continuous"
            score = 0.7
        elif cv < 0.50:
            classification = "Variable"
            score = 0.5
        else:
            classification = "Discontinuous"
            score = 0.3

        return {
            "continuity_score": score,
            "classification": classification,
            "thickness_cv": cv,
            "thickness_mean_m": thickness_stats["mean_m"],
            "thickness_std_m": thickness_stats["std_m"],
        }


if __name__ == "__main__":
    # Generate synthetic narrow-vein deposit
    vein = VeinModel.from_synthetic_data(
        strike_length_m=30, down_dip_length_m=40,
        avg_thickness_m=0.8, dip_degrees=70
    )

    print("=== Vein Model Summary ===")
    for k, v in vein.summary().items():
        print(f"  {k}: {v:,.2f}" if isinstance(v, float) else f"  {k}: {v}")

    print("\n=== Thickness Statistics ===")
    for k, v in vein.thickness_stats().items():
        print(f"  {k}: {v:.3f}")

    print("\n=== Contained Gold (at 10 g/t) ===")
    for k, v in vein.contained_metal(grade_g_t=10.0, metal="Au").items():
        print(f"  {k}: {v:,.2f}" if isinstance(v, float) else f"  {k}: {v}")

    print("\n=== Continuity Analysis ===")
    for k, v in VeinContinuity.continuity_score(vein).items():
        print(f"  {k}: {v:,.3f}" if isinstance(v, float) else f"  {k}: {v}")
