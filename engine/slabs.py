CESS_RATE = 0.04


def apply_cess(tax: float) -> float:
    """Add 4% health and education cess."""
    return round(tax * (1 + CESS_RATE), 2)


def apply_87a_rebate(tax: float, income: float, regime: str) -> float:
    """
    Section 87A Rebate (FY 2024-25):
      Old Regime : income <= 5,00,000  → full rebate (max ₹12,500)
      New Regime : income <= 7,00,000  → full rebate (max ₹25,000)

    NOTE: Rebate is applied BEFORE cess.
    If tax <= rebate_limit the effective tax becomes 0.
    """
    if regime == "old":
        if income <= 500000:
            return 0.0
    elif regime == "new":
        if income <= 700000:
            return 0.0
    return tax


# ─────────────────────────────────────────────
#  OLD REGIME SLABS  (FY 2024-25, no change)
# ─────────────────────────────────────────────

def old_regime_tax(income: float) -> float:
    """
    Old regime slabs (before cess & rebate):
      0       – 2,50,000 :  0%
      2,50,001 – 5,00,000 :  5%
      5,00,001 – 10,00,000 : 20%
      10,00,001+            : 30%
    """
    if income <= 250_000:
        return 0.0
    if income <= 500_000:
        return (income - 250_000) * 0.05
    if income <= 1_000_000:
        return 12_500 + (income - 500_000) * 0.20
    return 12_500 + 100_000 + (income - 1_000_000) * 0.30


# ─────────────────────────────────────────────
#  NEW REGIME SLABS  (FY 2024-25, Budget 2023)
# ─────────────────────────────────────────────

def new_regime_tax(income: float) -> float:
    """
    New regime slabs (before cess & rebate):
      0        – 3,00,000 :  0%
      3,00,001 – 6,00,000 :  5%
      6,00,001 – 9,00,000 : 10%
      9,00,001 – 12,00,000 : 15%
      12,00,001 – 15,00,000 : 20%
      15,00,001+            : 30%
    """
    if income <= 300_000:
        return 0.0
    if income <= 600_000:
        return (income - 300_000) * 0.05
    if income <= 900_000:
        return 15_000 + (income - 600_000) * 0.10
    if income <= 1_200_000:
        return 45_000 + (income - 900_000) * 0.15
    if income <= 1_500_000:
        return 90_000 + (income - 1_200_000) * 0.20
    return 150_000 + (income - 1_500_000) * 0.30
