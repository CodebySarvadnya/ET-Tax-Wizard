# ─────────────────────────────────────────────
#  SECTION 80C
# ─────────────────────────────────────────────

def calculate_80c_deduction(epf: float, declared_80c: float, extra_80c: float) -> dict:
    """
    80C limit = ₹1,50,000.
    Sources counted: EPF (employee) + employer-declared investments + extra (PPF/ELSS/LIC).
    """
    epf = max(epf, 0)
    declared_80c = max(declared_80c, 0)
    extra_80c = max(extra_80c, 0)

    total_80c = epf + declared_80c + extra_80c
    allowed_80c = min(total_80c, 150_000)

    return {
        "total_80c_investment": total_80c,
        "allowed_80c_deduction": allowed_80c,
        "remaining_80c_gap": max(150_000 - total_80c, 0),
    }


# ─────────────────────────────────────────────
#  SECTION 80D  (Health Insurance)
# ─────────────────────────────────────────────

def calculate_80d_deduction(
    self_amount: float,
    parents_amount: float,
    self_age: int,
    parents_senior: bool,
) -> dict:
    """
    80D limits (FY 2024-25):
      Self/Family : ₹25,000 (<60 yrs)  |  ₹50,000 (60+ yrs)
      Parents     : ₹25,000 (non-senior) | ₹50,000 (senior citizen)
    """
    self_amount = max(self_amount, 0)
    parents_amount = max(parents_amount, 0)

    self_limit = 50_000 if self_age >= 60 else 25_000
    parent_limit = 50_000 if parents_senior else 25_000

    allowed_self = min(self_amount, self_limit)
    allowed_parents = min(parents_amount, parent_limit)

    return {
        "allowed_80d_self": allowed_self,
        "allowed_80d_parents": allowed_parents,
        "total_80d_deduction": allowed_self + allowed_parents,
        "self_limit": self_limit,
        "parent_limit": parent_limit,
    }


# ─────────────────────────────────────────────
#  NPS  (80CCD(1B) + 80CCD(2))
# ─────────────────────────────────────────────

def calculate_nps_deductions(
    employee_nps: float,
    employer_nps: float,
    basic_salary: float,
) -> dict:
    """
    80CCD(1B) : Voluntary employee NPS — extra ₹50,000 over 80C (Old Regime only)
    80CCD(2)  : Employer NPS contribution — 10% of Basic (private) | 14% (govt)
                Available in BOTH regimes.
    """
    employee_nps = max(employee_nps, 0)
    employer_nps = max(employer_nps, 0)
    basic_salary = max(basic_salary, 0)

    allowed_80ccd1b = min(employee_nps, 50_000)

    employer_limit = 0.10 * basic_salary          # 10% for private employees
    allowed_80ccd2 = min(employer_nps, employer_limit)

    return {
        "allowed_80ccd1b": allowed_80ccd1b,
        "allowed_80ccd2": allowed_80ccd2,
        "employer_nps_limit": employer_limit,
    }


# ─────────────────────────────────────────────
#  SECTION 24(b) — Home Loan Interest
# ─────────────────────────────────────────────

def calculate_home_loan_interest(home_loan_interest: float) -> float:
    """
    Section 24(b): Max ₹2,00,000 for self-occupied property (Old Regime).
    Let-out property: no limit, but losses capped for set-off.
    """
    return min(max(home_loan_interest, 0), 200_000)


# ─────────────────────────────────────────────
#  SECTION 80TTA / 80TTB — Savings Interest
# ─────────────────────────────────────────────

def calculate_80tta_ttb(savings_interest: float, age: int) -> dict:
    """
    80TTA : Savings a/c interest — ₹10,000 limit (age < 60)
    80TTB : ALL interest (savings + FD) — ₹50,000 limit (senior citizens, 60+)
    """
    savings_interest = max(savings_interest, 0)

    if age >= 60:
        allowed = min(savings_interest, 50_000)
        section = "80TTB"
        limit = 50_000
    else:
        allowed = min(savings_interest, 10_000)
        section = "80TTA"
        limit = 10_000

    return {
        "section": section,
        "savings_interest_input": savings_interest,
        "allowed_deduction": allowed,
        "limit": limit,
    }


# ─────────────────────────────────────────────
#  SURCHARGE  (for high incomes)
# ─────────────────────────────────────────────

def calculate_surcharge(tax_before_cess: float, income: float, regime: str) -> float:
    """
    Surcharge on income tax (before cess):
      Old/New Regime:
        50L – 1Cr  : 10%
        1Cr  – 2Cr : 15%
        2Cr  – 5Cr : 25%  (Old) | 25% capped at 15% (New from FY24)
        5Cr+        : 37%  (Old) | 25% capped at 15% (New from FY24)

    For New Regime (FY 2023+), surcharge is capped at 25% max.
    """
    if income <= 5_000_000:
        return 0.0

    if income <= 10_000_000:
        rate = 0.10
    elif income <= 20_000_000:
        rate = 0.15
    elif income <= 50_000_000:
        rate = 0.25
    else:
        rate = 0.15 if regime == "new" else 0.37   # New regime capped at 15%

    return tax_before_cess * rate


# ─────────────────────────────────────────────
#  MISSED DEDUCTION DETECTOR
# ─────────────────────────────────────────────

def detect_missed_deductions(data: dict, calc_results: dict) -> list:
    """
    Generates actionable missed-deduction hints with potential savings.
    Returns list of dicts: { hint, potential_saving }
    """
    missed = []
    gap_80c = calc_results["80c"]["remaining_80c_gap"]

    if gap_80c > 0:
        missed.append({
            "section": "80C",
            "hint": f"80C gap of ₹{gap_80c:,.0f} — invest in PPF, ELSS, or LIC to save up to ₹{gap_80c * 0.30:,.0f} in tax",
            "potential_saving": gap_80c * 0.30,
        })

    if data["self_80d"] == 0 and data["parents_80d"] == 0:
        missed.append({
            "section": "80D",
            "hint": "80D health insurance not claimed — save up to ₹7,800 (₹25,000 × 30% slab)",
            "potential_saving": 7_800,
        })

    if data["employee_nps"] == 0:
        missed.append({
            "section": "80CCD(1B)",
            "hint": "NPS 80CCD(1B) not used — invest ₹50,000 for immediate ₹15,600 tax saving",
            "potential_saving": 15_600,
        })

    if data["savings_interest"] > 10_000 and data["age"] < 60:
        missed.append({
            "section": "80TTA",
            "hint": "Savings account interest exceeds ₹10,000 — ensure you claimed 80TTA",
            "potential_saving": 0,
        })

    if data["home_loan_interest"] == 0 and data.get("is_rented", False):
        missed.append({
            "section": "Sec 24(b)",
            "hint": "You pay rent but have no home loan — consider if a home loan suits your plan",
            "potential_saving": 0,
        })

    return missed
