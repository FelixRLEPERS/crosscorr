# Makes scripts/ a regular package so tests can import
# ``from scripts.abs_loss_ratio_ci import ...`` (R1, audit 2026-12-28).
# Packaging is unaffected: setuptools ``packages.find`` excludes ``scripts*``.
