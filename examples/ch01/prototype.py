"""Theo Brandt's weekend prototype (fictional, constructed teaching example).

An AI assistant wrote this from the prompt "Write a Python function that checks whether
an expense needs manager approval. Our limit is $500." Nobody asked what "limit" means.
"""


def needs_approval(amount: float) -> bool:
    return amount >= 500
