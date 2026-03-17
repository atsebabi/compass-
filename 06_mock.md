# Prompt 06 — Mock Fallback Mode (with Application Drafts)

Implement `agent/mock.py`. This is your demo insurance policy.
The mock now includes realistic application draft data for the new feature.

```python
# agent/mock.py
import asyncio
import json

MOCK_TRACE = [
    "Analyzing your situation...",
    "[Nemotron Nano-9b] Reading and extracting key facts...",
    "Understood: Single mother of 2 children, recently unemployed in San Jose",
    "Household of 3, monthly income: $800, location: San Jose, CA",
    "Checking eligibility across 5 federal programs...",
    "✓ SNAP (CalFresh): qualifies — estimated $766/month",
    "✓ Medi-Cal: qualifies — estimated $300/month (value of $0 premium coverage)",
    "✓ CHIP / Healthy Kids: children qualify — low-cost coverage",
    "✓ LIHEAP Energy Assistance: qualifies — estimated $300 one-time",
    "✗ WIC: children are ages 4 and 7, program requires children under 5",
    "Found 4 qualifying programs — up to $1,366/month in support",
    "Searching for local offices in San Jose...",
    "Found local SNAP (CalFresh) resources in San Jose",
    "Found local Medi-Cal resources in San Jose",
    "Building your personalized benefit packet...",
    "[Nemotron Super-120b] Synthesizing eligibility results...",
    "Eligibility complete. You qualify for $1,366/month in support.",
    "Generating pre-filled application drafts...",
    "[Nemotron Super-120b] Pre-filling application forms with your information...",
    "Done. 4 application drafts ready — approximately 72% pre-filled from your situation.",
    "Download your packet and walk in ready to apply.",
]

MOCK_PACKET = {
    "greeting": "We understand this is a difficult time, and we're here to help you access every dollar of support you've earned.",
    "summary": "You qualify for 4 programs providing up to $1,366/month in combined support.",
    "total_monthly_estimate": 1366,
    "programs": [
        {
            "name": "SNAP (CalFresh)",
            "status": "eligible",
            "estimated_monthly_benefit": 766,
            "benefit_description": "Monthly food assistance loaded onto an EBT card, accepted at most grocery stores.",
            "apply_url": "https://www.getcalfresh.org",
            "local_url": "https://www.getcalfresh.org",
            "required_documents": [
                "California ID or Driver's License",
                "Proof of income (pay stubs, gig work records)",
                "Proof of residence (utility bill or lease)",
                "Social Security numbers for all household members"
            ],
            "processing_time": "30 days (expedited 3-day processing available)",
            "priority": 1,
        },
        {
            "name": "Medi-Cal",
            "status": "eligible",
            "estimated_monthly_benefit": 300,
            "benefit_description": "Full health insurance with $0 premium covering doctor visits, prescriptions, dental, and vision.",
            "apply_url": "https://www.coveredca.com/apply/",
            "local_url": "https://www.sccgov.org/sites/ssa/Pages/Medical.aspx",
            "required_documents": [
                "Proof of income",
                "California residency proof",
                "Social Security numbers",
            ],
            "processing_time": "45 days",
            "priority": 2,
        },
        {
            "name": "CHIP / Healthy Kids",
            "status": "eligible",
            "estimated_monthly_benefit": 0,
            "benefit_description": "Low-cost health coverage for your children. $13/month per child, $39/month family maximum.",
            "apply_url": "https://www.coveredca.com/apply/",
            "local_url": "https://www.coveredca.com/apply/",
            "required_documents": [
                "Children's birth certificates",
                "Proof of income",
                "California residency proof"
            ],
            "processing_time": "30 days",
            "priority": 3,
        },
        {
            "name": "LIHEAP Energy Assistance",
            "status": "eligible",
            "estimated_monthly_benefit": 300,
            "benefit_description": "One-time payment of $300–$1,000 applied directly to your utility bill.",
            "apply_url": "https://www.csd.ca.gov/Pages/LIHEAPHome.aspx",
            "local_url": "https://www.csd.ca.gov/Pages/LIHEAPHome.aspx",
            "required_documents": [
                "Most recent utility bill",
                "Proof of income",
                "California ID",
                "Lease or mortgage statement"
            ],
            "processing_time": "2-4 weeks",
            "priority": 4,
        },
    ],
    "immediate_next_steps": [
        "Apply for CalFresh (SNAP) online at getcalfresh.org — takes 10 minutes, may qualify for expedited 3-day processing",
        "Apply for Medi-Cal at coveredca.com — one application covers you and your children",
        "Call 211 (free) to find your nearest in-person office in San Jose",
        "Gather documents: CA ID, pay stubs or gig records, utility bill, Social Security cards",
        "Ask about emergency SNAP benefits — recent job loss qualifies for expedited processing",
    ],
    "documents_master_list": [
        "California ID or Driver's License",
        "Social Security numbers (yours and children's)",
        "Proof of income — last 30 days (pay stubs, gig work records, or unemployment award letter)",
        "Proof of California residence (utility bill, lease, or bank statement with address)",
        "Children's birth certificates",
        "Most recent utility bill",
    ],
    "encouragement": "You've taken the hardest step by asking for help — these programs exist exactly for situations like yours, and you've earned every one of them.",
}

MOCK_APPLICATION_DRAFTS = {
    "snap": {
        "program_id": "snap",
        "program_name": "SNAP (CalFresh)",
        "form_fields": {
            "applicant_name": "Maria Garcia",
            "date_of_birth": "01/01/1992",
            "phone_number": "(408) 555-0100",
            "address": "San Jose, CA (full address needed)",
            "household_size": "3",
            "household_members": [
                {"name": "Applicant", "age": 34, "relationship": "Self"},
                {"name": "Child 1", "age": 4, "relationship": "Child"},
                {"name": "Child 2", "age": 7, "relationship": "Child"},
            ],
            "monthly_gross_income": "$800.00",
            "income_sources": ["Gig / contract work"],
            "employment_status": "Recently unemployed",
            "requesting_expedited": "YES",
            "food_purchase_amount": "$240.00 estimated",
            "has_utilities": "YES",
            "date": "03/16/2026",
            "special_notes": "Recently unemployed — requesting expedited 3-day processing",
        },
        "special_flags": [
            "Qualifies for EXPEDITED processing (3 days) due to recent job loss",
            "Apply online at getcalfresh.org in 10 minutes",
        ],
        "estimated_processing_time": "3 days (expedited)",
        "application_url": "https://www.getcalfresh.org",
        "completion_percentage": 78,
    },
    "medi_cal": {
        "program_id": "medi_cal",
        "program_name": "Medi-Cal",
        "form_fields": {
            "applicant_name": "Maria Garcia",
            "date_of_birth": "01/01/1992",
            "phone_number": "(408) 555-0100",
            "address": "San Jose, CA (full address needed)",
            "household_size": "3",
            "household_members": [
                {"name": "Applicant", "age": 34, "relationship": "Self"},
                {"name": "Child 1", "age": 4, "relationship": "Child"},
                {"name": "Child 2", "age": 7, "relationship": "Child"},
            ],
            "monthly_gross_income": "$800.00",
            "income_sources": ["Gig / contract work"],
            "employment_status": "Recently unemployed",
            "requesting_coverage_for": "Self and all household members",
            "current_insurance": "None",
            "immigration_status": "citizen",
            "date": "03/16/2026",
        },
        "special_flags": [
            "Coverage can start same month if approved",
        ],
        "estimated_processing_time": "45 days",
        "application_url": "https://www.coveredca.com/apply/",
        "completion_percentage": 75,
    },
    "chip": {
        "program_id": "chip",
        "program_name": "CHIP / Healthy Kids",
        "form_fields": {
            "applicant_name": "Maria Garcia",
            "date_of_birth": "01/01/1992",
            "phone_number": "(408) 555-0100",
            "address": "San Jose, CA (full address needed)",
            "household_size": "3",
            "household_members": [
                {"name": "Applicant", "age": 34, "relationship": "Self"},
                {"name": "Child 1", "age": 4, "relationship": "Child"},
                {"name": "Child 2", "age": 7, "relationship": "Child"},
            ],
            "monthly_gross_income": "$800.00",
            "income_sources": ["Gig / contract work"],
            "employment_status": "Recently unemployed",
            "children_to_enroll": "Child age 4, Child age 7",
            "monthly_premium": "$13/child, $39 family maximum",
            "date": "03/16/2026",
        },
        "special_flags": [
            "Both children qualify based on income and age",
        ],
        "estimated_processing_time": "30 days",
        "application_url": "https://www.coveredca.com/apply/",
        "completion_percentage": 70,
    },
    "liheap": {
        "program_id": "liheap",
        "program_name": "LIHEAP Energy Assistance",
        "form_fields": {
            "applicant_name": "Maria Garcia",
            "date_of_birth": "01/01/1992",
            "phone_number": "(408) 555-0100",
            "address": "San Jose, CA (full address needed)",
            "household_size": "3",
            "household_members": [
                {"name": "Applicant", "age": 34, "relationship": "Self"},
                {"name": "Child 1", "age": 4, "relationship": "Child"},
                {"name": "Child 2", "age": 7, "relationship": "Child"},
            ],
            "monthly_gross_income": "$800.00",
            "income_sources": ["Gig / contract work"],
            "employment_status": "Recently unemployed",
            "utility_company": "PG&E / San Jose area",
            "account_number": "(bring utility bill to appointment)",
            "assistance_type": "Regular benefit",
            "date": "03/16/2026",
        },
        "special_flags": [
            "Bring most recent utility bill to appointment",
            "One-time benefit paid directly to utility company",
        ],
        "estimated_processing_time": "2-4 weeks",
        "application_url": "https://www.csd.ca.gov/Pages/LIHEAPHome.aspx",
        "completion_percentage": 68,
    },
}


async def get_mock_stream():
    """
    Yields SSE events with natural timing.
    Three event types: trace, result, applications.
    """
    # Stream reasoning trace with varied timing
    for i, line in enumerate(MOCK_TRACE):
        if i < 4:
            await asyncio.sleep(0.35)
        elif i < 11:
            await asyncio.sleep(0.55)
        elif i < 15:
            await asyncio.sleep(0.7)
        else:
            await asyncio.sleep(0.45)

        yield {"type": "trace", "text": line}

    # Brief pause before results appear
    await asyncio.sleep(0.6)

    # Send eligibility result
    yield {
        "type": "result",
        "packet": MOCK_PACKET,
        "eligible_programs": MOCK_PACKET["programs"],
    }

    # Pause before application drafts appear
    await asyncio.sleep(0.8)

    # Send application drafts
    yield {
        "type": "applications",
        "drafts": MOCK_APPLICATION_DRAFTS,
    }

    yield {"type": "done"}
```

## Verification

```bash
USE_MOCK=true python main.py &
sleep 2

# Full stream — count events by type
curl -N -X POST http://localhost:8000/demo \
  -H "Content-Type: application/json" | grep "^data:"

# Expect to see:
# - ~21 trace events
# - 1 result event (with packet and eligible_programs)
# - 1 applications event (with 4 program drafts)
# - 1 done event

# Total runtime should be 9-12 seconds — natural, not instant, not slow
```

Time the full mock run. If it completes in under 7 seconds, increase sleep values.
If it takes more than 14 seconds, decrease them.
The timing is part of the demo experience.
