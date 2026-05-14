"""
Synthetic EM Survey Forward Model
====================================

Educational forward model for understanding electromagnetic (EM) subsurface
imaging. Models the response a borehole EM probe would observe when a
conductive ore vein is present in the surrounding rock.

This is a teaching-grade simplified model — not a substitute for proper
EM modelling software (e.g. SimPEG, EMTomo).

References:
- Telford, Geldart & Sheriff (1990) — Applied Geophysics
- Nabighian (1988) — Electromagnetic Methods in Applied Geophysics

Author: David Rocha
"""

import numpy as np
import pandas as pd
from typing import Optional


class ConductivityModel:
    """
    Represents the electrical conductivity contrast that drives EM response.

    Typical conductivity values (S/m):
        - Granite / quartz (host rock): 1e-5 to 1e-3
        - Sulphide veins (galena, sphalerite, pyrite): 1 to 1000
        - Massive sulphides: 100 to 10000

    Contrast between conductive ore and resistive host rock generates the
    secondary EM field that EM probes detect.
    """

    TYPICAL_CONDUCTIVITIES = {
        "granite": 1e-4,
        "basalt": 1e-3,
        "limestone": 1e-3,
        "shale": 1e-2,
        "disseminated_sulphide": 0.1,
        "semi_massive_sulphide": 10,
        "massive_sulphide": 1000,
        "graphite": 100,
    }

    @classmethod
    def conductivity(cls, material: str) -> float:
        return cls.TYPICAL_CONDUCTIVITIES.get(material, 1e-3)

    @classmethod
    def contrast_ratio(cls, ore_material: str, host_material: str) -> float:
        """Conductivity contrast (ore / host)."""
        return cls.conductivity(ore_material) / cls.conductivity(host_material)


class EMSurveySynthetic:
    """
    Synthetic forward model for borehole EM probe responses.

    Models response amplitude as a function of:
    - Distance from probe to vein (radial)
    - Vein thickness
    - Conductivity contrast (ore / host)
    - Probe operating frequency
    """

    def __init__(self, vein_thickness_m: float = 0.8,
                 vein_distance_m: float = 1.5,
                 ore_material: str = "semi_massive_sulphide",
                 host_material: str = "granite",
                 frequency_hz: float = 1000,
                 probe_sensitivity: float = 1.0):
        """
        Parameters
        ----------
        vein_thickness_m : float
            Vein thickness in metres.
        vein_distance_m : float
            Perpendicular distance from probe to vein.
        ore_material : str
            Mineralization type (governs conductivity).
        host_material : str
            Surrounding rock (governs background).
        frequency_hz : float
            EM operating frequency. Lower = deeper penetration.
        """
        self.thickness = vein_thickness_m
        self.distance = vein_distance_m
        self.ore = ore_material
        self.host = host_material
        self.frequency = frequency_hz
        self.sensitivity = probe_sensitivity

    def conductivity_contrast(self) -> float:
        return ConductivityModel.contrast_ratio(self.ore, self.host)

    def skin_depth_m(self) -> float:
        """
        EM skin depth in the host rock.

        delta = sqrt(2 / (mu * sigma * omega))
        where mu = 4*pi*1e-7, sigma = conductivity, omega = 2*pi*freq
        """
        mu_0 = 4 * np.pi * 1e-7
        sigma_host = ConductivityModel.conductivity(self.host)
        omega = 2 * np.pi * self.frequency
        return float(np.sqrt(2 / (mu_0 * sigma_host * omega)))

    def response_amplitude(self) -> float:
        """
        Approximate secondary field amplitude at the probe.

        Simplified model:
            A ~ (contrast) * (thickness) * exp(-distance/skin_depth) / distance^2

        Real EM tools use proprietary inversion algorithms — this is a
        conceptual approximation.
        """
        contrast = self.conductivity_contrast()
        skin = self.skin_depth_m()

        # Geometric decay + attenuation
        decay = np.exp(-self.distance / skin)
        geometric = 1 / max(self.distance, 0.1) ** 2

        amplitude = contrast * self.thickness * decay * geometric * self.sensitivity
        return float(amplitude)

    def signal_to_noise(self, noise_floor: float = 1e-3) -> float:
        """Signal-to-noise ratio in dB."""
        signal = self.response_amplitude()
        return float(20 * np.log10(max(signal, 1e-12) / noise_floor))

    def detection_probability(self, snr_threshold_db: float = 10) -> dict:
        """Probability of confident detection."""
        snr = self.signal_to_noise()
        return {
            "snr_db": snr,
            "threshold_db": snr_threshold_db,
            "detectable": snr >= snr_threshold_db,
            "confidence": "high" if snr >= 20 else "moderate" if snr >= 10 else "low",
        }

    def summary(self) -> dict:
        """EM survey response summary."""
        return {
            "vein_thickness_m": self.thickness,
            "probe_distance_m": self.distance,
            "ore_material": self.ore,
            "host_material": self.host,
            "conductivity_contrast": self.conductivity_contrast(),
            "frequency_hz": self.frequency,
            "skin_depth_m": self.skin_depth_m(),
            "response_amplitude": self.response_amplitude(),
            "snr_db": self.signal_to_noise(),
        }


class SyntheticSurvey:
    """Simulate a full borehole EM survey by sweeping probe position."""

    @staticmethod
    def sweep_distance(thickness_m: float = 0.8,
                        distance_range: tuple = (0.1, 5.0),
                        n_points: int = 50,
                        **kwargs) -> pd.DataFrame:
        """Sweep probe-to-vein distance and record response."""
        distances = np.linspace(*distance_range, n_points)
        rows = []
        for d in distances:
            em = EMSurveySynthetic(vein_thickness_m=thickness_m,
                                    vein_distance_m=d, **kwargs)
            rows.append({
                "distance_m": d,
                "amplitude": em.response_amplitude(),
                "snr_db": em.signal_to_noise(),
            })
        return pd.DataFrame(rows)

    @staticmethod
    def sweep_thickness(distance_m: float = 1.5,
                         thickness_range: tuple = (0.1, 3.0),
                         n_points: int = 30,
                         **kwargs) -> pd.DataFrame:
        """Sweep vein thickness and record response."""
        thicknesses = np.linspace(*thickness_range, n_points)
        rows = []
        for t in thicknesses:
            em = EMSurveySynthetic(vein_thickness_m=t,
                                    vein_distance_m=distance_m, **kwargs)
            rows.append({
                "thickness_m": t,
                "amplitude": em.response_amplitude(),
                "snr_db": em.signal_to_noise(),
            })
        return pd.DataFrame(rows)


if __name__ == "__main__":
    print("=== Single EM Reading ===")
    em = EMSurveySynthetic(vein_thickness_m=0.8, vein_distance_m=1.5,
                            ore_material="semi_massive_sulphide",
                            host_material="granite")
    for k, v in em.summary().items():
        print(f"  {k}: {v:,.4g}" if isinstance(v, float) else f"  {k}: {v}")

    print("\n=== Detection Confidence ===")
    for k, v in em.detection_probability().items():
        print(f"  {k}: {v}")

    print("\n=== Distance Sweep (first 5) ===")
    sweep = SyntheticSurvey.sweep_distance(n_points=10)
    print(sweep.head().to_string(index=False))
