from engine.old_regime import calculate_old_regime_tax
from engine.new_regime import calculate_new_regime_tax
from engine.deductions import (
    calculate_80c_deduction,
    detect_missed_deductions,
)


def compare_tax_regimes(data: dict) -> dict:
    """
    Runs both regimes, compares, detects missed deductions,
    computes regime switch threshold, and prepares the full
    JSON payload for the LLM explainer.
    """

    # ── RUN BOTH REGIMES ───────────────────────────────────────────
    old_result = calculate_old_regime_tax(data)
    new_result = calculate_new_regime_tax(data)

    # ── BEST REGIME ────────────────────────────────────────────────
    if old_result["final_tax"] < new_result["final_tax"]:
        better_regime = "Old Regime"
        tax_saving = new_result["final_tax"] - old_result["final_tax"]
    elif new_result["final_tax"] < old_result["final_tax"]:
        better_regime = "New Regime"
        tax_saving = old_result["final_tax"] - new_result["final_tax"]
    else:
        better_regime = "Both Equal"
        tax_saving = 0.0

    # ── MISSED DEDUCTIONS ──────────────────────────────────────────
    calc_80c = calculate_80c_deduction(
        epf=data["epf_employee"],
        declared_80c=data["declared_80c"],
        extra_80c=data["extra_80c"],
    )
    calc_results = {"80c": calc_80c}
    missed = detect_missed_deductions(data, calc_results)

    total_potential_saving = sum(m.get("potential_saving", 0) for m in missed)

    # ── WHAT-IF SIMULATOR ──────────────────────────────────────────
    # Shows impact of filling all 80C + adding 80D + NPS in old regime
    what_if = _simulate_optimised_old_regime(data, old_result)

    # ── REGIME SWITCH THRESHOLD ────────────────────────────────────
    threshold_info = _find_regime_switch_threshold(data)

    # ── SUMMARY ────────────────────────────────────────────────────
    return {
        "old_regime": old_result,
        "new_regime": new_result,
        "better_regime": better_regime,
        "tax_saving_by_choosing_better": tax_saving,
        "missed_deductions": missed,
        "total_potential_saving": total_potential_saving,
        "what_if_optimised": what_if,
        "regime_switch_threshold": threshold_info,
    }


# ─────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────

def _simulate_optimised_old_regime(data: dict, current_old: dict) -> dict:
    """
    Simulate the old regime with ALL deductions maximised:
      80C → ₹1,50,000 | 80D → ₹25,000 | NPS → ₹50,000
    Returns the optimised tax and how much extra you'd save.
    """
    optimised_data = dict(data)
    optimised_data["extra_80c"] = max(
        0,
        150_000 - data["epf_employee"] - data["declared_80c"]
    )
    optimised_data["self_80d"]    = max(data["self_80d"], 25_000)
    optimised_data["employee_nps"] = max(data["employee_nps"], 50_000)

    optimised_result = calculate_old_regime_tax(optimised_data)

    return {
        "optimised_tax": optimised_result["final_tax"],
        "current_tax": current_old["final_tax"],
        "additional_saving": max(
            current_old["final_tax"] - optimised_result["final_tax"], 0
        ),
        "optimised_taxable_income": optimised_result["net_taxable_income"],
    }


def _find_regime_switch_threshold(data: dict) -> dict:
    """
    Binary-search to find the total deduction amount at which
    Old Regime tax == New Regime tax.
    Returns the threshold deduction value and the crossover context.
    """
    low, high = 0, 500_000
    threshold = None

    for _ in range(40):   # 40 iterations → precision < ₹1
        mid = (low + high) / 2
        test_data = dict(data)
        test_data["extra_80c"] = 0
        test_data["declared_80c"] = 0
        test_data["epf_employee"] = 0
        test_data["self_80d"] = 0
        test_data["parents_80d"] = 0
        test_data["employee_nps"] = 0
        test_data["home_loan_interest"] = 0
        test_data["savings_interest"] = 0
        # Inject synthetic total deduction as extra_80c proxy
        test_data["extra_80c"] = min(mid, 150_000)
        test_data["self_80d"]   = max(mid - 150_000, 0)

        old = calculate_old_regime_tax(test_data)
        new = calculate_new_regime_tax(test_data)

        if old["final_tax"] < new["final_tax"]:
            high = mid
        else:
            low = mid
        threshold = mid

    return {
        "breakeven_deduction": round(threshold, 0),
        "note": (
            "If your total Chapter VI-A deductions exceed this amount, "
            "Old Regime saves more tax for you."
        ),
    }
