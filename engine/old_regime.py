from engine.slabs import old_regime_tax, apply_cess, apply_87a_rebate
from engine.hra import calculate_hra_exemption
from engine.deductions import (
    calculate_80c_deduction,
    calculate_80d_deduction,
    calculate_nps_deductions,
    calculate_home_loan_interest,
    calculate_80tta_ttb,
    calculate_surcharge,
)

STANDARD_DEDUCTION = 50_000


def calculate_old_regime_tax(data: dict) -> dict:
    """
    Complete Old Regime tax calculation (FY 2024-25).
    Deductions available: HRA, Std Deduction, Prof Tax, 80C, 80D,
                          80CCD(1B) NPS, 24(b) Home Loan, 80TTA/TTB.
    Applies: Section 87A rebate + surcharge + 4% cess.
    """

    # ── GROSS SALARY ───────────────────────────────────────────────
    gross_salary = (
        data["basic_salary"]
        + data["hra_received"]
        + data["special_allowance"]
        + data["other_allowances"]
        + data["lta"]
    )

    # ── HRA EXEMPTION ──────────────────────────────────────────────
    hra_result = calculate_hra_exemption(
        basic_salary=data["basic_salary"],
        hra_received=data["hra_received"],
        monthly_rent=data["monthly_rent"],
        is_metro=data["is_metro"],
    )

    # ── TAXABLE SALARY AFTER EXEMPTIONS ───────────────────────────
    professional_tax = min(data.get("professional_tax", 0), 2_500)   # PT capped at ₹2,500/yr
    taxable_salary = (
        gross_salary
        - hra_result["hra_exemption"]
        - STANDARD_DEDUCTION
        - professional_tax
    )

    # ── CHAPTER VI-A DEDUCTIONS ────────────────────────────────────
    calc_80c = calculate_80c_deduction(
        epf=data["epf_employee"],
        declared_80c=data["declared_80c"],
        extra_80c=data["extra_80c"],
    )

    calc_80d = calculate_80d_deduction(
        self_amount=data["self_80d"],
        parents_amount=data["parents_80d"],
        self_age=data["age"],
        parents_senior=data["parents_senior"],
    )

    calc_nps = calculate_nps_deductions(
        employee_nps=data["employee_nps"],
        employer_nps=data["employer_nps"],
        basic_salary=data["basic_salary"],
    )

    home_loan_deduction = calculate_home_loan_interest(data["home_loan_interest"])

    tta_ttb = calculate_80tta_ttb(
        savings_interest=data["savings_interest"],
        age=data["age"],
    )

    total_deductions = (
        calc_80c["allowed_80c_deduction"]
        + calc_80d["total_80d_deduction"]
        + calc_nps["allowed_80ccd1b"]        # 80CCD(1B) only; 80CCD(2) employer is separate
        + home_loan_deduction
        + tta_ttb["allowed_deduction"]
    )

    net_taxable_income = max(taxable_salary - total_deductions, 0)

    # ── TAX COMPUTATION ────────────────────────────────────────────
    tax_before_rebate = old_regime_tax(net_taxable_income)
    tax_after_rebate  = apply_87a_rebate(tax_before_rebate, net_taxable_income, "old")
    surcharge         = calculate_surcharge(tax_after_rebate, net_taxable_income, "old")
    tax_with_surcharge = tax_after_rebate + surcharge
    final_tax          = apply_cess(tax_with_surcharge)

    # ── RESULT ─────────────────────────────────────────────────────
    return {
        "gross_salary": gross_salary,
        "hra": hra_result,
        "standard_deduction": STANDARD_DEDUCTION,
        "professional_tax": professional_tax,
        "taxable_salary_after_exemptions": taxable_salary,
        "deductions": {
            "80c": calc_80c,
            "80d": calc_80d,
            "nps": calc_nps,
            "home_loan": home_loan_deduction,
            "80tta_ttb": tta_ttb,
            "total_deductions": total_deductions,
        },
        "net_taxable_income": net_taxable_income,
        "tax_before_rebate": tax_before_rebate,
        "tax_after_rebate": tax_after_rebate,
        "surcharge": surcharge,
        "final_tax": final_tax,
    }
