"""Unit tests for narrow-vein-mining-analytics modules."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from orebody_geometry import VeinModel, VeinContinuity
from drill_trajectory import DrillTrajectory, DrillPlanOptimizer, CourseCorrection
from recovery_simulator import RecoveryScenario, ScenarioComparison
from em_survey_model import EMSurveySynthetic, ConductivityModel, SyntheticSurvey
from mining_economics import PrecisionMiningProject, MethodComparison
from esg_permitting import ESGScorecard, PermittingTimeline, RiskAssessment


def test_vein_model():
    vein = VeinModel.from_synthetic_data()
    assert vein.n_contact_points > 0
    assert vein.avg_thickness_m() > 0
    assert vein.volume_m3() > 0
    assert vein.tonnage_tonnes() > 0
    summary = vein.summary()
    assert "strike_length_m" in summary


def test_vein_continuity():
    vein = VeinModel.from_synthetic_data()
    cont = VeinContinuity.continuity_score(vein)
    assert 0 < cont["continuity_score"] <= 1


def test_drill_trajectory():
    traj = DrillTrajectory(collar=(0, 0, 0), azimuth_deg=90, dip_deg=-70, length_m=45)
    points = traj.trajectory_points(n_points=20)
    assert points.shape == (20, 3)
    end = traj.end_point()
    assert len(end) == 3


def test_drill_optimization():
    vein = VeinModel.from_synthetic_data()
    opt = DrillPlanOptimizer(vein)
    traj = DrillTrajectory(collar=(0, 0, 0), azimuth_deg=90, dip_deg=-70, length_m=45)
    result = opt.evaluate_trajectory(traj, n_simulations=10)
    assert "hit_rate" in result


def test_recovery_scenarios():
    vein = VeinModel.from_synthetic_data()
    s = RecoveryScenario(vein, method="precision")
    stats = s.statistics(n_simulations=50)
    assert stats["recovery_p50_pct"] >= 0
    assert stats["recovery_p50_pct"] <= 100


def test_scenario_comparison():
    vein = VeinModel.from_synthetic_data()
    comp = ScenarioComparison.compare_methods(vein, n_simulations=50)
    assert len(comp) == 4  # 4 methods


def test_em_survey():
    em = EMSurveySynthetic(vein_thickness_m=0.8, vein_distance_m=1.5)
    summary = em.summary()
    assert summary["response_amplitude"] > 0
    assert "snr_db" in summary


def test_conductivity():
    cond = ConductivityModel.conductivity("granite")
    assert cond > 0
    contrast = ConductivityModel.contrast_ratio("massive_sulphide", "granite")
    assert contrast > 1


def test_mining_economics():
    p = PrecisionMiningProject(method="precision")
    summary = p.summary()
    assert summary["npv_usd"] != 0
    assert summary["irr_pct"] > 0


def test_method_comparison():
    comp = MethodComparison.compare()
    assert len(comp) == 2
    # Precision should have higher NPV due to lower CAPEX
    precision_npv = comp.iloc[0]["npv_usd"]
    conventional_npv = comp.iloc[1]["npv_usd"]
    assert precision_npv > conventional_npv


def test_esg():
    project = {
        "surface_footprint_ha": 5, "water_use_m3_t": 0.5,
        "ghg_emissions_kgco2e_t": 15, "waste_rock_ratio": 0.3,
        "biodiversity_disturbance": 15, "reclamation_complexity": 20,
        "local_employment_pct": 65, "indigenous_engagement": 80,
        "community_acceptance": 75, "safety_record": 85,
        "regulatory_compliance": 95, "transparency_reporting": 80,
        "board_diversity": 55, "anti_corruption_policy": 95,
    }
    esg = ESGScorecard(project)
    score = esg.overall_score()
    assert 0 <= score["composite_esg_score"] <= 100
    assert "rating" in score


def test_permitting():
    pt = PermittingTimeline("small_footprint")
    timeline = pt.expected_timeline()
    assert len(timeline) > 0
    assert pt.total_months() > 0


def test_risk_assessment():
    risks = {"grade_variability": 4, "dilution_risk": 2}
    df = RiskAssessment.score_project(risks)
    assert len(df) > 0
    assert "severity" in df.columns


if __name__ == "__main__":
    test_vein_model()
    test_vein_continuity()
    test_drill_trajectory()
    test_drill_optimization()
    test_recovery_scenarios()
    test_scenario_comparison()
    test_em_survey()
    test_conductivity()
    test_mining_economics()
    test_method_comparison()
    test_esg()
    test_permitting()
    test_risk_assessment()
    print("All 13 tests passed!")
