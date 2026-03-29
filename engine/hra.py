def calculate_hra_exemption(
    basic_salary: float,
    hra_received: float,
    monthly_rent: float,
    is_metro: bool,
) -> dict:
    """
    HRA Exemption (Old Regime only) — minimum of three conditions:
      1. Actual HRA received from employer
      2. 50% of basic salary (metro city) OR 40% (non-metro)
      3. Annual rent paid − 10% of basic salary  [floored at 0]

    If no rent is paid, exemption = 0 (cannot claim HRA without paying rent).
    """
    basic_salary = max(basic_salary, 0)
    hra_received = max(hra_received, 0)
    monthly_rent = max(monthly_rent, 0)

    # If no rent paid, no HRA exemption
    if monthly_rent == 0:
        return {
            "annual_rent": 0,
            "percent_of_basic": 0,
            "rent_minus_10_percent_basic": 0,
            "hra_received": hra_received,
            "hra_exemption": 0,
            "note": "No rent paid — HRA exemption is nil",
        }

    annual_rent = monthly_rent * 12
    percent_of_basic = 0.50 * basic_salary if is_metro else 0.40 * basic_salary
    rent_minus_basic = max(annual_rent - 0.10 * basic_salary, 0)

    hra_exemption = min(hra_received, percent_of_basic, rent_minus_basic)

    return {
        "annual_rent": annual_rent,
        "percent_of_basic": percent_of_basic,
        "rent_minus_10_percent_basic": rent_minus_basic,
        "hra_received": hra_received,
        "hra_exemption": hra_exemption,
        "metro": is_metro,
    }
