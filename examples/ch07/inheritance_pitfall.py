"""Why a promotion should not change an object's class."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Staff:
    employee_id: str
    name: str


@dataclass(frozen=True)
class ManagerStaff(Staff):  # inheritance used to model a role
    direct_reports: tuple[str, ...] = ()


@dataclass(frozen=True)
class Person:
    employee_id: str
    name: str
    role: str  # the role is data, not a type


aisha_v1 = Staff("E-103", "Aisha Rahman")
print("Inheritance: is Aisha a ManagerStaff?", isinstance(aisha_v1, ManagerStaff))
print(
    "  Promotion builds a new object of a new class; "
    "anything holding the old one is stale."
)

aisha_v2 = Person("E-103", "Aisha Rahman", "employee")
promoted = replace(aisha_v2, role="manager")
print(
    "Role as data:",
    aisha_v2.role,
    "->",
    promoted.role,
    "(same class, one field changed)",
)
