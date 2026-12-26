"""
AI Supply Chain Resilience & Risk Toolkit
Weighted Multi-Criteria Supplier Risk Scoring & Monte Carlo Disruption Simulation

Author: Muhammad Awais Liaqat
ORCID: https://orcid.org/0009-0007-6283-4376
"""

import random
from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class SupplierProfile:
    supplier_id: str
    material: str
    lead_time_days: float
    geopolitical_risk: float      # 0.0 (low) to 1.0 (high)
    single_source_dependency: float  # 0.0 (multi-sourced) to 1.0 (sole-source)
    on_time_rate: float           # 0.0 to 1.0


def calculate_risk_score(s: SupplierProfile) -> float:
    """Computes a weighted supplier risk index on a 0–100 scale."""
    lead_time_norm = min(s.lead_time_days / 90.0, 1.0)
    reliability_risk = 1.0 - max(0.0, min(1.0, s.on_time_rate))

    score = (
        0.30 * lead_time_norm
        + 0.25 * s.geopolitical_risk
        + 0.25 * s.single_source_dependency
        + 0.20 * reliability_risk
    )
    return round(score * 100.0, 2)


def simulate_lead_time_disruptions(
    base_lead_time_days: float,
    disruption_prob: float = 0.15,
    max_delay_days: float = 28.0,
    trials: int = 1000,
    seed: int = 42,
) -> Dict[str, float]:
    """Monte Carlo simulation estimating P50, P95, and expected lead time."""
    rng = random.Random(seed)
    outcomes: List[float] = []

    for _ in range(trials):
        delay = rng.uniform(5.0, max_delay_days) if rng.random() < disruption_prob else 0.0
        outcomes.append(base_lead_time_days + delay)

    outcomes.sort()
    p50 = outcomes[int(0.50 * trials)]
    p95 = outcomes[int(0.95 * trials)]
    avg = sum(outcomes) / len(outcomes)

    return {
        "base_days": base_lead_time_days,
        "expected_days": round(avg, 2),
        "p50_days": round(p50, 2),
        "p95_days": round(p95, 2),
    }


if __name__ == "__main__":
    suppliers = [
        SupplierProfile("SUP-101", "Specialty Catalyst", 65, 0.72, 0.90, 0.84),
        SupplierProfile("SUP-204", "Industrial Solvent", 22, 0.25, 0.30, 0.96),
    ]

    for sup in suppliers:
        print(f"{sup.supplier_id} ({sup.material}) Risk Score: {calculate_risk_score(sup)}/100")

    sim = simulate_lead_time_disruptions(base_lead_time_days=45.0)
    print("Monte Carlo Disruption Summary:", sim)
