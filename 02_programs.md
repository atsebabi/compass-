# Prompt 02 — Eligibility Rules Database

Implement `agent/programs.py` — the hardcoded benefits eligibility database.
This is the reliable backbone of Compass. It must never require an API call.

## Implementation

Create a `PROGRAMS` list of dicts with this exact schema for each program:

```python
{
    "id": str,                        # snake_case identifier
    "name": str,                      # display name
    "full_name": str,                 # official program name
    "description": str,               # 1-2 sentence plain English description
    "income_limit_pct_fpl": float,    # e.g. 130.0 means 130% of FPL
    "fpl_2024": dict,                 # {1: 15060, 2: 20440, ...} by household size
    "income_ceiling": dict,           # computed: fpl_2024[size] * income_limit_pct_fpl / 100
    "max_monthly_benefit": dict,      # {1: int, 2: int, 3: int, 4: int} estimated $/month
    "benefit_description": str,       # what the benefit actually covers
    "who_qualifies": list[str],       # bullet points of key eligibility criteria
    "required_documents": list[str],  # exactly what to bring
    "apply_url": str,                 # direct California application URL
    "apply_phone": str,               # phone number
    "local_search_query": str,        # template: "{city} {program} apply in person"
    "processing_time": str,           # e.g. "30 days"
    "category": str,                  # "food" | "health" | "energy" | "nutrition"
}
```

## The 5 Programs

### 1. SNAP (Food Stamps)
- `income_limit_pct_fpl`: 130
- `fpl_2024`: {1: 15060, 2: 20440, 3: 25820, 4: 31200, 5: 36580, 6: 41960}
- `max_monthly_benefit`: {1: 291, 2: 535, 3: 766, 4: 973, 5: 1155, 6: 1386}
- Key qualifier: gross monthly income must be at or below 130% FPL
- `apply_url`: "https://www.getcalfresh.org"
- `apply_phone`: "1-877-847-3663"
- Documents: CA ID, proof of income, proof of residence, Social Security numbers

### 2. Medi-Cal (California Medicaid)
- `income_limit_pct_fpl`: 138
- No premium for individuals/families below 138% FPL
- Children covered up to 266% FPL under CHIP/Healthy Kids
- `apply_url`: "https://www.coveredca.com/apply/"
- `apply_phone`: "1-800-300-1506"
- Documents: proof of income, CA residency, citizenship/immigration status

### 3. CHIP / Healthy Families California
- `income_limit_pct_fpl`: 266
- For children under 19 only
- Low-cost premiums ($13/month per child, $39/month family max)
- `apply_url`: "https://www.coveredca.com/apply/"
- Documents: child's birth certificate, proof of income, CA residency

### 4. LIHEAP (Low Income Home Energy Assistance)
- `income_limit_pct_fpl`: 60  # of state median income, ~equivalent
- One-time payment or ongoing assistance, avg $300-$1000
- Also covers energy crisis situations
- `apply_url`: "https://www.csd.ca.gov/Pages/LIHEAPHome.aspx"
- `apply_phone`: "1-866-675-6623"
- Documents: utility bills, proof of income, CA ID, lease/mortgage

### 5. WIC (Women, Infants, Children)
- `income_limit_pct_fpl`: 185
- For pregnant women, new mothers, infants, children under 5
- ~$50/month in food benefits + nutrition counseling
- `apply_url`: "https://www.cdph.ca.gov/Programs/CFH/DWICSN/Pages/Program-Landing1.aspx"
- `apply_phone`: "1-888-942-9675"
- Documents: proof of income, ID, proof of CA residency, child's immunization records

## Helper Functions

Also implement these utility functions in `programs.py`:

```python
def get_income_ceiling(program: dict, household_size: int) -> float:
    """Returns monthly income ceiling for a given household size."""

def check_basic_eligibility(program: dict, monthly_income: float, household_size: int) -> bool:
    """Pure Python income check. Returns True if income is below ceiling."""

def get_all_programs() -> list:
    """Returns the PROGRAMS list."""

def get_program_by_id(program_id: str) -> dict | None:
    """Looks up a program by its id field."""
```

## Verification

```python
# Run this check at the bottom of programs.py under if __name__ == "__main__":
from agent.programs import check_basic_eligibility, get_all_programs

# Single mom, $800/month, household of 3
test_income = 800
test_size = 3

for p in get_all_programs():
    eligible = check_basic_eligibility(p, test_income, test_size)
    ceiling = get_income_ceiling(p, test_size)
    print(f"{p['name']}: {'✓ ELIGIBLE' if eligible else '✗ not eligible'} (ceiling: ${ceiling:.0f}/mo)")
```

Expected: all 5 programs should show ELIGIBLE for this scenario.
