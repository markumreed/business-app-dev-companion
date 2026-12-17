"""Steps 3 and 4: competing explanations for each report, and inputs whose
results tell them apart.

Each prediction was written before the run. Inputs go through the
preserved v1.2.1 import.
"""

from runs import run_night

EXPERIMENTS = {
    "D-1": {
        "explanations": [
            "(a) the comparison happens before conversion",
            "(b) a rounding error near the $500.00 limit",
        ],
        "inputs": [
            (
                "EUR 480.00 hotel, May 6 ($514.32)",
                "C-1,E-115,2027-05-06,lodging,480.00,0.00,EUR,x",
                "no approval",
                "approval",
            ),
            (
                "USD 514.32 hotel, May 6",
                "C-2,E-115,2027-05-06,lodging,514.32,0.00,USD,x",
                "approval",
                "approval",
            ),
            (
                "EUR 400.00 hotel, May 6 ($428.60)",
                "C-3,E-115,2027-05-06,lodging,400.00,0.00,EUR,x",
                "no approval",
                "no approval",
            ),
        ],
    },
    "D-2": {
        "explanations": [
            "(a) the gratuity is added twice",
            "(b) the limit was lowered to $450.00",
        ],
        "inputs": [
            (
                "USD 470.00 dinner incl. 40.00 gratuity",
                "C-4,E-114,2027-05-11,client_entertainment,470.00,40.00,USD,x",
                "510.00, approval",
                "470.00, approval",
            ),
            (
                "USD 480.00 supplies, no gratuity",
                "C-5,E-114,2027-05-11,supplies,480.00,0.00,USD,x",
                "480.00, no approval",
                "480.00, approval",
            ),
        ],
    },
}

for defect, plan in EXPERIMENTS.items():
    print(f"{defect}  {plan['explanations'][0]}\n     {plan['explanations'][1]}")
    for label, row, if_a, if_b in plan["inputs"]:
        result = run_night("before", [row])[0]
        approval = "approval" if result["approval"] else "no approval"
        observed = approval if defect == "D-1" else f"{result['usd']}, {approval}"
        print(f"  {label}")
        print(f"    {'if (a): ' + if_a:<29}{'if (b): ' + if_b:<26}observed: {observed}")
