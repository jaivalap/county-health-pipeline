# SAS cross-check (planned, Feb 2027)

Goal: re-fit the main Analysis 1 regression in SAS and confirm the coefficients match Python
within a small tolerance. This is an independent check of the Python model, not a second
analysis.

- Tool: SAS OnDemand for Academics (SAS Studio in the browser).
- Input: the processed county table exported from Python. Upload public data only.
- Output: a short comparison table committed to `sas/`; SAS output files stay local.
