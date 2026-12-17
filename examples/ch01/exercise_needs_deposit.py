"""Code-reading exercise: an assistant's rule for a fictional equipment rental firm."""


def needs_deposit(rental_days: int) -> bool:
    return not rental_days <= 14
