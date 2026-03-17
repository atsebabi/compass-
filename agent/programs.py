FPL_2024 = {1: 15060, 2: 20440, 3: 25820, 4: 31200, 5: 36580, 6: 41960}

PROGRAMS = [
    {
        "id": "snap",
        "name": "SNAP (Food Stamps)",
        "full_name": "Supplemental Nutrition Assistance Program (CalFresh)",
        "description": "Provides monthly funds on an EBT card to buy groceries for low-income households.",
        "income_limit_pct_fpl": 130.0,
        "fpl_2024": FPL_2024,
        "max_monthly_benefit": {1: 291, 2: 535, 3: 766, 4: 973, 5: 1155, 6: 1386},
        "benefit_description": "Monthly EBT card funds for purchasing groceries at approved retailers.",
        "who_qualifies": [
            "U.S. citizens or qualified non-citizens",
            "Gross monthly income at or below 130% of the Federal Poverty Level",
            "Must meet resource limits (most households exempt in CA)",
            "Able-bodied adults without dependents must meet work requirements",
        ],
        "required_documents": [
            "California ID or driver's license",
            "Proof of income (pay stubs, employer letter, or self-employment records)",
            "Proof of residence (utility bill, lease agreement)",
            "Social Security numbers for all household members",
        ],
        "apply_url": "https://www.getcalfresh.org",
        "apply_phone": "1-877-847-3663",
        "local_search_query": "{city} CalFresh SNAP apply in person",
        "processing_time": "30 days",
        "category": "food",
    },
    {
        "id": "medi_cal",
        "name": "Medi-Cal",
        "full_name": "Medi-Cal (California Medicaid)",
        "description": "Free or low-cost health coverage for low-income California residents.",
        "income_limit_pct_fpl": 138.0,
        "fpl_2024": FPL_2024,
        "max_monthly_benefit": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0},
        "benefit_description": "$0 premium health insurance covering doctor visits, hospital stays, prescriptions, mental health, and more.",
        "who_qualifies": [
            "California residents",
            "Income at or below 138% of the Federal Poverty Level",
            "U.S. citizens, permanent residents, or qualified immigrants",
            "Children covered up to 266% FPL under separate CHIP program",
        ],
        "required_documents": [
            "Proof of income (pay stubs, tax return, or self-employment records)",
            "Proof of California residency (utility bill, lease)",
            "Proof of citizenship or immigration status",
            "Social Security number",
        ],
        "apply_url": "https://www.coveredca.com/apply/",
        "apply_phone": "1-800-300-1506",
        "local_search_query": "{city} Medi-Cal enrollment apply in person",
        "processing_time": "45 days",
        "category": "health",
    },
    {
        "id": "chip",
        "name": "CHIP / Healthy Families",
        "full_name": "Children's Health Insurance Program (Healthy Families California)",
        "description": "Low-cost health coverage for children under 19 in families that earn too much for Medi-Cal.",
        "income_limit_pct_fpl": 266.0,
        "fpl_2024": FPL_2024,
        "max_monthly_benefit": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0},
        "benefit_description": "Low-cost health insurance for children ($13/month per child, $39/month family max) covering medical, dental, and vision.",
        "who_qualifies": [
            "Children under 19 years old",
            "Family income at or below 266% of the Federal Poverty Level",
            "California residents",
            "Not currently covered by other health insurance",
        ],
        "required_documents": [
            "Child's birth certificate",
            "Proof of income (pay stubs, tax return)",
            "Proof of California residency",
            "Social Security numbers for children",
        ],
        "apply_url": "https://www.coveredca.com/apply/",
        "apply_phone": "1-800-300-1506",
        "local_search_query": "{city} CHIP Healthy Families children health insurance apply",
        "processing_time": "30 days",
        "category": "health",
    },
    {
        "id": "liheap",
        "name": "LIHEAP",
        "full_name": "Low Income Home Energy Assistance Program",
        "description": "Helps low-income households pay heating and cooling bills with one-time or ongoing assistance.",
        "income_limit_pct_fpl": 60.0,
        "fpl_2024": FPL_2024,
        "max_monthly_benefit": {1: 300, 2: 300, 3: 300, 4: 300, 5: 300, 6: 300},
        "benefit_description": "One-time energy bill assistance averaging $300-$1,000, plus crisis assistance for utility shutoffs.",
        "who_qualifies": [
            "Household income at or below 60% of state median income",
            "Responsible for home energy costs (directly or included in rent)",
            "California residents",
            "Priority given to elderly, disabled, and families with young children",
        ],
        "required_documents": [
            "Recent utility bills (gas and/or electric)",
            "Proof of income for all household members",
            "California ID or driver's license",
            "Lease or mortgage statement",
        ],
        "apply_url": "https://www.csd.ca.gov/Pages/LIHEAPHome.aspx",
        "apply_phone": "1-866-675-6623",
        "local_search_query": "{city} LIHEAP energy assistance apply in person",
        "processing_time": "14-30 days",
        "category": "energy",
    },
    {
        "id": "wic",
        "name": "WIC",
        "full_name": "Special Supplemental Nutrition Program for Women, Infants, and Children",
        "description": "Provides nutritious foods, nutrition education, and referrals for pregnant women, new mothers, infants, and children under 5.",
        "income_limit_pct_fpl": 185.0,
        "fpl_2024": FPL_2024,
        "max_monthly_benefit": {1: 50, 2: 50, 3: 50, 4: 50, 5: 50, 6: 50},
        "benefit_description": "~$50/month in food benefits for approved nutritious foods, plus free nutrition counseling and breastfeeding support.",
        "who_qualifies": [
            "Pregnant or postpartum women",
            "Infants and children under 5 years old",
            "Income at or below 185% of the Federal Poverty Level",
            "California residents with a nutritional risk (assessed at appointment)",
        ],
        "required_documents": [
            "Proof of income (pay stubs, tax return, or benefit award letter)",
            "Photo ID for parent/guardian",
            "Proof of California residency",
            "Child's immunization records",
        ],
        "apply_url": "https://www.cdph.ca.gov/Programs/CFH/DWICSN/Pages/Program-Landing1.aspx",
        "apply_phone": "1-888-942-9675",
        "local_search_query": "{city} WIC office apply in person",
        "processing_time": "Same day at WIC office",
        "category": "nutrition",
    },
]


def get_income_ceiling(program: dict, household_size: int) -> float:
    """Returns monthly income ceiling for a given household size."""
    size = min(household_size, max(program["fpl_2024"].keys()))
    annual_fpl = program["fpl_2024"][size]
    return (annual_fpl * program["income_limit_pct_fpl"] / 100) / 12


def check_basic_eligibility(program: dict, monthly_income: float, household_size: int) -> bool:
    """Pure Python income check. Returns True if income is below ceiling."""
    ceiling = get_income_ceiling(program, household_size)
    return monthly_income <= ceiling


def get_all_programs() -> list:
    """Returns the PROGRAMS list."""
    return PROGRAMS


def get_program_by_id(program_id: str) -> dict | None:
    """Looks up a program by its id field."""
    for p in PROGRAMS:
        if p["id"] == program_id:
            return p
    return None


if __name__ == "__main__":
    test_income = 800
    test_size = 3

    for p in get_all_programs():
        eligible = check_basic_eligibility(p, test_income, test_size)
        ceiling = get_income_ceiling(p, test_size)
        print(f"{p['name']}: {'✓ ELIGIBLE' if eligible else '✗ not eligible'} (ceiling: ${ceiling:.0f}/mo)")
