"""
Mining Economics Module
=========================

NPV/IRR comparison between precision mining and conventional underground methods.
Uses case study figures from public narrow-vein deposit literature for benchmarking.

Reference figures (Newfoundland narrow-vein gold case study, public domain):
- Ore tonnes: 810,000 t
- Grade: 10.0 g/t Au
- Milling cost: $30/t
- Precision mining: $128/t mining cost, $30.5M CAPEX, NPV $162M
- Conventional underground (long-hole): $132/t mining cost, $77.8M CAPEX, NPV $97M

Author: David Rocha
"""

import numpy as np
import pandas as pd
from typing import Optional


class PrecisionMiningProject:
    """
    Project-level economics for precision (small-footprint) narrow-vein mining.

    Built around DCF (discounted cash flow) analysis. Default parameters
    reflect publicly reported narrow-vein gold project figures.
    """

    # Default cost structure (USD per tonne mined)
    DEFAULT_COSTS = {
        "precision": {
            "mining_usd_t": 128,
            "milling_usd_t": 30,
            "initial_capex_usd": 30_500_000,
            "lateral_dev_usd_m": 0,
            "vertical_dev_usd_m": 0,
            "g_and_a_pct": 0.10,
        },
        "conventional_longhole": {
            "mining_usd_t": 132,
            "milling_usd_t": 30,
            "initial_capex_usd": 77_800_000,
            "lateral_dev_usd_m": 7400,
            "vertical_dev_usd_m": 3700,
            "g_and_a_pct": 0.12,
        },
    }

    def __init__(self, ore_tonnes: float = 810_000,
                 grade_g_t: float = 10.0,
                 metal: str = "Au",
                 metal_price_usd_oz: float = 2000,
                 recovery_pct: float = 0.85,
                 dilution_pct: float = 0.17,
                 method: str = "precision",
                 mining_cost_usd_t: float = None,
                 milling_cost_usd_t: float = None,
                 initial_capex_usd: float = None,
                 discount_rate: float = 0.08,
                 production_years: int = 5,
                 royalty_pct: float = 0.03,
                 tax_rate: float = 0.25):
        """
        Parameters
        ----------
        ore_tonnes : float
            In-situ ore tonnage.
        grade_g_t : float
            Metal grade in grams per tonne.
        metal_price_usd_oz : float
            Spot price USD per troy ounce.
        recovery_pct : float
            Process recovery (fraction).
        dilution_pct : float
            Mining dilution (fraction; reduces head grade).
        method : str
            'precision' or 'conventional_longhole'.
        """
        self.ore_tonnes = ore_tonnes
        self.grade = grade_g_t
        self.metal = metal
        self.metal_price = metal_price_usd_oz
        self.recovery = recovery_pct
        self.dilution = dilution_pct
        self.method = method

        # Apply method defaults if not overridden
        defaults = self.DEFAULT_COSTS.get(method, self.DEFAULT_COSTS["precision"])
        self.mining_cost = mining_cost_usd_t if mining_cost_usd_t is not None else defaults["mining_usd_t"]
        self.milling_cost = milling_cost_usd_t if milling_cost_usd_t is not None else defaults["milling_usd_t"]
        self.capex = initial_capex_usd if initial_capex_usd is not None else defaults["initial_capex_usd"]
        self.lateral_dev_cost = defaults["lateral_dev_usd_m"]
        self.vertical_dev_cost = defaults["vertical_dev_usd_m"]
        self.g_and_a_pct = defaults["g_and_a_pct"]

        self.discount_rate = discount_rate
        self.production_years = production_years
        self.royalty = royalty_pct
        self.tax_rate = tax_rate

    def diluted_grade(self) -> float:
        """Effective head grade accounting for dilution."""
        return self.grade / (1 + self.dilution)

    def total_mined_tonnes(self) -> float:
        """Total tonnage including dilution."""
        return self.ore_tonnes * (1 + self.dilution)

    def annual_production_tonnes(self) -> float:
        return self.total_mined_tonnes() / self.production_years

    def contained_metal_oz(self) -> float:
        """In-situ contained metal in troy ounces."""
        contained_g = self.ore_tonnes * self.grade
        return contained_g / 31.1035

    def recoverable_metal_oz(self) -> float:
        """Recoverable metal after process recovery."""
        return self.contained_metal_oz() * self.recovery

    def annual_revenue(self) -> float:
        """Annual revenue (constant production assumed)."""
        annual_oz = self.recoverable_metal_oz() / self.production_years
        gross = annual_oz * self.metal_price
        return gross * (1 - self.royalty)

    def annual_opex(self) -> float:
        """Annual operating cost."""
        annual_t = self.annual_production_tonnes()
        mining = annual_t * self.mining_cost
        milling = annual_t * self.milling_cost
        subtotal = mining + milling
        g_and_a = subtotal * self.g_and_a_pct
        return mining + milling + g_and_a

    def annual_pretax_cash_flow(self) -> float:
        return self.annual_revenue() - self.annual_opex()

    def annual_after_tax_cash_flow(self) -> float:
        pretax = self.annual_pretax_cash_flow()
        # Simplified tax: applied to positive cashflow only
        return pretax * (1 - self.tax_rate) if pretax > 0 else pretax

    def cash_flow_series(self) -> pd.DataFrame:
        """Year-by-year cash flow."""
        rows = []
        # Year 0: CAPEX outflow
        rows.append({
            "year": 0,
            "revenue_usd": 0,
            "opex_usd": 0,
            "capex_usd": self.capex,
            "cash_flow_usd": -self.capex,
        })
        # Production years
        annual_cf = self.annual_after_tax_cash_flow()
        for year in range(1, self.production_years + 1):
            rows.append({
                "year": year,
                "revenue_usd": self.annual_revenue(),
                "opex_usd": self.annual_opex(),
                "capex_usd": 0,
                "cash_flow_usd": annual_cf,
            })
        df = pd.DataFrame(rows)
        # Compute discount factors and PV
        df["discount_factor"] = 1 / (1 + self.discount_rate) ** df["year"]
        df["pv_usd"] = df["cash_flow_usd"] * df["discount_factor"]
        df["cumulative_pv_usd"] = df["pv_usd"].cumsum()
        return df

    def npv(self) -> float:
        """Net Present Value."""
        cf = self.cash_flow_series()
        return float(cf["pv_usd"].sum())

    def irr(self, n_iters: int = 1000, tol: float = 1e-5) -> float:
        """Internal Rate of Return — bisection method."""
        cf_values = self.cash_flow_series()["cash_flow_usd"].values
        years = np.arange(len(cf_values))

        def npv_at_rate(r):
            return np.sum(cf_values / (1 + r) ** years)

        low, high = -0.99, 5.0
        if npv_at_rate(low) * npv_at_rate(high) > 0:
            return float("nan")  # No sign change — IRR undefined

        for _ in range(n_iters):
            mid = (low + high) / 2
            val = npv_at_rate(mid)
            if abs(val) < tol:
                return float(mid)
            if val > 0:
                low = mid
            else:
                high = mid
        return float((low + high) / 2)

    def payback_years(self) -> float:
        """Years to recover initial CAPEX from cumulative cash flow."""
        cf = self.cash_flow_series()
        cumulative = cf["cash_flow_usd"].cumsum()
        positive = cumulative[cumulative >= 0]
        if len(positive) == 0:
            return float("inf")
        return float(positive.index[0])

    def all_in_sustaining_cost(self) -> float:
        """AISC per ounce — simplified."""
        total_costs = self.annual_opex() * self.production_years + self.capex
        return float(total_costs / self.recoverable_metal_oz())

    def summary(self) -> dict:
        """Project economics summary."""
        return {
            "method": self.method,
            "ore_tonnes": self.ore_tonnes,
            "grade_g_t": self.grade,
            "metal_price_usd_oz": self.metal_price,
            "recoverable_oz": self.recoverable_metal_oz(),
            "initial_capex_usd": self.capex,
            "mining_cost_usd_t": self.mining_cost,
            "annual_revenue_usd": self.annual_revenue(),
            "annual_opex_usd": self.annual_opex(),
            "npv_usd": self.npv(),
            "irr_pct": self.irr() * 100,
            "payback_years": self.payback_years(),
            "aisc_usd_oz": self.all_in_sustaining_cost(),
        }


class MethodComparison:
    """Compare precision vs conventional mining economics on the same deposit."""

    @staticmethod
    def compare(ore_tonnes: float = 810_000,
                 grade_g_t: float = 10.0,
                 metal_price_usd_oz: float = 2000,
                 precision_recovery: float = 0.85,
                 conventional_recovery: float = 0.60,
                 precision_dilution: float = 0.17,
                 conventional_dilution: float = 0.40) -> pd.DataFrame:
        """Build side-by-side comparison DataFrame."""
        precision = PrecisionMiningProject(
            ore_tonnes=ore_tonnes, grade_g_t=grade_g_t,
            metal_price_usd_oz=metal_price_usd_oz,
            recovery_pct=precision_recovery, dilution_pct=precision_dilution,
            method="precision",
        )
        conventional = PrecisionMiningProject(
            ore_tonnes=ore_tonnes, grade_g_t=grade_g_t,
            metal_price_usd_oz=metal_price_usd_oz,
            recovery_pct=conventional_recovery, dilution_pct=conventional_dilution,
            method="conventional_longhole",
        )
        return pd.DataFrame([precision.summary(), conventional.summary()])

    @staticmethod
    def sensitivity_metal_price(price_range: tuple = (1500, 3000),
                                  n_points: int = 10, **kwargs) -> pd.DataFrame:
        """Sensitivity of NPV to metal price."""
        prices = np.linspace(*price_range, n_points)
        rows = []
        for p in prices:
            comp = MethodComparison.compare(metal_price_usd_oz=p, **kwargs)
            rows.append({
                "metal_price_usd_oz": p,
                "npv_precision_usd": comp.iloc[0]["npv_usd"],
                "npv_conventional_usd": comp.iloc[1]["npv_usd"],
                "advantage_precision_usd": comp.iloc[0]["npv_usd"] - comp.iloc[1]["npv_usd"],
            })
        return pd.DataFrame(rows)


if __name__ == "__main__":
    print("=== Precision Mining Project ===")
    p = PrecisionMiningProject(method="precision")
    for k, v in p.summary().items():
        print(f"  {k}: {v:,.2f}" if isinstance(v, float) else f"  {k}: {v}")

    print("\n=== Method Comparison ===")
    comp = MethodComparison.compare()
    cols = ["method", "initial_capex_usd", "annual_revenue_usd",
            "npv_usd", "irr_pct", "payback_years"]
    print(comp[cols].to_string(index=False))

    print("\n=== Metal Price Sensitivity ===")
    sens = MethodComparison.sensitivity_metal_price()
    print(sens.to_string(index=False))
