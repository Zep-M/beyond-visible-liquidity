# Local verification

30 tests passed in the build environment (Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, sortedcontainers 2.4.0, pytest 9.0.2). The command-line synthetic example ran successfully. This includes the six original synthetic test functions and newly written seeded invariants, direct CRPS comparisons, and synthetic allocation/refresh checks. CI is configured for Python 3.11 and 3.12 but has not run on GitHub yet. No raw-data replay or private model inference was performed. Dependencies have compatible ranges; there is no verified cross-platform lockfile.

Revision verification: the 30 tests, synthetic demo, headline-claim script and all ten figure builds passed again. The notebook was executed and saved with outputs. GitHub-hosted CI remains unverified.
