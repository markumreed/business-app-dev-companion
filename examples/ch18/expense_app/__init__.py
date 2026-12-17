"""Kestrel Ridge Outfitters' expense application, v1.6 (fictional case).

Layers, each depending only on the layers below it:
    presentation  cli.py, web_pages.py,       turn input into calls; show results
                  nightly_import.py
    service       services.py, preview.py,    one operation per business action;
                  approvals.py, explain.py,   v1.6: who is signed in (accounts.py)
                  accounts.py, access.py      and what they may do (access.py)
    data access   storage.py, csv_io.py,      SQLite, files, the bank's rate API,
                  policy_source.py, rates.py, and the model server
                  model_client.py
    domain        policy.py, domain.py        the rules; depends on nothing
Settings come from the environment (config.py).
"""
