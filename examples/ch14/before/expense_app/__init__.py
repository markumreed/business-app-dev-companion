"""Kestrel Ridge Outfitters' expense application, v1.2.1 (fictional case).

Layers, each depending only on the layers below it:
    presentation  cli.py, web_form.py,        turn input into calls; show results
                  nightly_import.py
    service       services.py                 one operation per business action
    data access   storage.py, csv_io.py,      SQLite, files, and the bank's rate API
                  policy_source.py, rates.py
    domain        policy.py, domain.py        the rules; depends on nothing
Settings come from the environment (config.py).
"""
