from engine.slabs import new_regime_tax, apply_cess, apply_87a_rebate
from engine.deductions import calculate_nps_deductions, calculate_surcharge

STANDARD_DEDUCTION = 50_000   # Introduced for new regime from FY 2023-24


def calculate_new_regime_tax(data: dict) -> dict:
    """
    Complete New Regime tax calculation (FY 2024-25).
    Only deductions allowed:
      - Standard Deduction (₹50,000)
      - Employer NPS 80CCD(2) — 10% of basic for private employees
    Applies: Section 87A rebate (≤₹7L) + surcharge + 4% cess.
    """

    # ── GROSS SALARY ───────────────────────────────────────────────
    gross_salary = (
        data["basic_salary"]
        + data["hra_received"]
        + data["special_allowance"]
        + data["other_allowances"]
        + data["lta"]
    )

    # ── EMPLOYER NPS 80CCD(2) — only deduction besides std ─────────
    calc_nps = calculate_nps_deductions(
        employee_nps=data["employee_nps"],   # not used in new regime
        employer_nps=data["employer_nps"],
        basic_salary=data["basic_salary"],
    )
    employer_nps_deduction = calc_nps["allowed_80ccd2"]

    # ── TAXABLE INCOME ─────────────────────────────────────────────
    # BUG FIX: Original code calculated employer_nps_deduction but never
    # subtracted it from net_taxable_income. Fixed here.
    net_taxable_income = max(
        gross_salary - STANDARD_DEDUCTION - employer_nps_deduction,
        0,
    )

    # ── TAX COMPUTATION ────────────────────────────────────────────
    tax_before_rebate  = new_regime_tax(net_taxable_income)
    tax_after_rebate   = apply_87a_rebate(tax_before_rebate, net_taxable_income, "new")
    surcharge          = calculate_surcharge(tax_after_rebate, net_taxable_income, "new")
    tax_with_surcharge = tax_after_rebate + surcharge
    final_tax          = apply_cess(tax_with_surcharge)

    # ── RESULT ─────────────────────────────────────────────────────
    return {
        "gross_salary": gross_salary,
        "standard_deduction": STANDARD_DEDUCTION,
        "employer_nps_deduction": employer_nps_deduction,
        "net_taxable_income": net_taxable_income,
        "tax_before_rebate": tax_before_rebate,
        "tax_after_rebate": tax_after_rebate,
        "surcharge": surcharge,
        "final_tax": final_tax,
    }
