"""The CR-12 impact scenarios, written down before any code changed (fictional case).

E-117 Mei Chen and E-114 Jun Park are employees reporting to Aisha Rahman (E-103);
E-102 Lucia Ferreira is the regional director. CR-12 takes effect on July 1, 2027.
The expected outcomes are the team's predictions, confirmed by Renée Okafor on April 28.
"""

from datetime import date

JUL_6, JUN_30 = date(2027, 7, 6), date(2027, 6, 30)
CLIENT = "client_entertainment"

SCENARIOS = [  # label, employee, category, amount, expense date, what CR-12 requires
    (
        "Employee  $600.00 lodging      Jul 6",
        "E-117",
        "lodging",
        "600.00",
        JUL_6,
        "approval E-103",
    ),
    (
        "Employee  $499.99 supplies     Jul 6",
        "E-117",
        "supplies",
        "499.99",
        JUL_6,
        "no approval",
    ),
    (
        "Employee  $500.00 lodging      Jul 6",
        "E-117",
        "lodging",
        "500.00",
        JUL_6,
        "approval E-103",
    ),
    (
        "Director  $600.00 lodging      Jul 6",
        "E-102",
        "lodging",
        "600.00",
        JUL_6,
        "no approval",
    ),
    (
        "Director  $749.99 lodging      Jul 6",
        "E-102",
        "lodging",
        "749.99",
        JUL_6,
        "no approval",
    ),
    (
        "Director  $750.00 lodging      Jul 6",
        "E-102",
        "lodging",
        "750.00",
        JUL_6,
        "approval E-101",
    ),
    (
        "Director  $750.01 lodging      Jul 6",
        "E-102",
        "lodging",
        "750.01",
        JUL_6,
        "approval E-101",
    ),
    (
        "Director  $800.00 airfare      Jul 6",
        "E-102",
        "airfare",
        "800.00",
        JUL_6,
        "approval E-101",
    ),
    (
        "Employee   $40.00 client lunch Jul 6",
        "E-114",
        CLIENT,
        "40.00",
        JUL_6,
        "approval E-103",
    ),
    (
        "Employee    $0.01 client gift  Jul 6",
        "E-114",
        CLIENT,
        "0.01",
        JUL_6,
        "approval E-103",
    ),
    (
        "Employee  $600.00 client meal  Jul 6",
        "E-114",
        CLIENT,
        "600.00",
        JUL_6,
        "approval E-103",
    ),
    (
        "Employee   $40.00 client lunch Jun 30",
        "E-114",
        CLIENT,
        "40.00",
        JUN_30,
        "no approval",
    ),
    (
        "Director  $600.00 lodging      Jun 30",
        "E-102",
        "lodging",
        "600.00",
        JUN_30,
        "refused",
    ),
]
