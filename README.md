# Beyond Visible Liquidity
[![Research tests](https://github.com/Zep-M/beyond-visible-liquidity/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Zep-M/beyond-visible-liquidity/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-blue)
![Research](https://img.shields.io/badge/Research-Market%20Microstructure-334155)

**Predicting Order Book Dynamics Using Market-by-Order Data**  
*The Limits of Order-Level Predictability Under Aggregation and Execution Latency*

**Zep Marinc** — BSc student, Econometrics & Data Science, Vrije Universiteit Amsterdam. Independent personal research project, not an official university publication.

Independent quantitative research on CME E-mini Nasdaq-100 futures. The project examines how order composition, queue position and age contribute to predictions of individual resting-order outcomes, future liquidity, and price reactions. It also examines execution constraints and negative results. Developed with substantial AI assistance; see [AI collaboration](AI_COLLABORATION.md).

> **Independent working paper, not peer reviewed.** The empirical supplement contains aggregate research statistics only. Underlying data remain subject to applicable Databento/CME terms. No raw market data is included.

[Read the paper (PDF)](paper/beyond_visible_liquidity.pdf) · [Methodology](docs/METHODOLOGY.md) · [Validation protocol](protocols/chronology.md) · [AI collaboration](AI_COLLABORATION.md)

![Daily predictive gains by task](figures/research_overview.svg)

## Evidence at a glance

| Scope | Value |
|---|---:|
| Market-by-order messages, approximately as logged | 530.8 million |
| Trading sessions | 15 |
| Individual order observations | 1,885,544 |
| Fixed-price observations | 145,800 |
| Original contested FIFO agreement (equal-day) | 97.427% |
| Revised conditional FIFO agreement (equal-day) | 99.998% at 96.749% coverage |

The original FIFO acceptance criterion passed on **0/15 days**; the revised criterion, developed after inspecting the pilot, passed on 15/15. Neither is a measure of whole-book accuracy. The October message count is approximate and not independently recounted.

| Task | Relative improvement | Evidence status |
|---|---:|---|
| Wall-cohort initial fill: L3 vs aggregate | 5.435% lower log loss; 10/10 days | Initially frozen November MBO evaluation |
| Individual fill / withdrawal: TIME → FULL | 3.646% / 3.487% lower log loss | Reused holdout |
| Withdrawal: AGE vs QUEUE | 1.188% lower log loss; 10/10 days | Reused holdout |
| Shuffled AGE vs QUEUE | −0.013% gain | Off-manifold diagnostic |
| Relative-wall total depth | 0.319% lower CRPS | Task-specific frozen |
| Retained depth ≥10 contracts | 1.811% lower CRPS; 6/10 days ≥2%; **failed** | Task-specific frozen |
| Conditional breakout vs historical null | −0.156% gain; AUC 0.515; **failed** | Task-specific frozen |
| Passive execution | All 12 tested configurations negative net P&L | October development |

Different tasks and scoring rules are not directly comparable information measures. The AGE shuffle breaks the FIFO age–rank relationship and cannot identify causal or specifically order-level information. No trading profitability is claimed.

![Order-level ablation](figures/feature_ablation.svg)

![Frozen confirmation results](figures/november_validation.svg)

The research combines event-driven reconstruction, queue accounting, conditional probability forecasts, scenario scoring and staged validation. Its contribution is a documented comparison of where incremental information helps and where the tested methods do not meet their criteria.

## Research implementation

| Module | What is included |
|---|---|
| `blv/book.py`, `priority.py`, `refresh.py` | Original book, queue and completed-event refresh algorithms |
| `blv/audit_core.py`, `audit.py` | FIFO allocation and conditional retrospective audit |
| `blv/contact.py`, `sampled_labels.py`, `decomposition.py` | Event/sampled label logic and retained-volume decomposition |
| `blv/scoring.py`, `inference.py`, `diagnostics.py` | Ensemble CRPS, binary scoring, sign-flip comparisons, within-group permutation |
| `tests/`, `examples/` | Original synthetic checks and new regression/invariant checks; artificial data only |

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
make test
make examples
```

Run `make verify` to recompute the headline claims from the supplied aggregate tables, and `make figures` to regenerate the ten figures. Python 3.11+; no vendor account or API key needed. The public code consists of selected genuine algorithms, not the complete research pipeline. See [methodology](docs/METHODOLOGY.md), [evaluation chronology](protocols/chronology.md) and [source provenance](protocols/source_provenance.json).

## Data and reproducibility

This package includes the paper and selected aggregate evidence. No separate data publication clearance is asserted. It excludes all licensed raw and processed data, private features, fitted models, training and execution pipelines, and exploratory strategy code. Synthetic tests are reproducible; empirical model fitting is not reproducible from this distribution. [Data availability](DATA.md).

## AI-assisted research

ChatGPT provided substantial research and implementation assistance; Claude reviewed methods and revised the manuscript. Zep Marinc directed the research and executed the computational experiments. AI review is not independent replication. [Full declaration](AI_COLLABORATION.md).

Working research, not peer reviewed. No open-source or permissive code license is granted. All rights reserved to the extent applicable.

## Citation

Marinc, Z. (2026). *Beyond Visible Liquidity: Predicting Order Book Dynamics Using Market-by-Order Data*. Independent working paper. See [CITATION.cff](CITATION.cff).

## Verification scope

The synthetic tests and aggregate-result checks have passed locally. GitHub-hosted CI is configured for Python 3.11 and 3.12; see the Actions tab for actual run status. The raw-data replay and fitted-model inference were not independently reproduced. Bibliographic records were cross-checked against publisher, institutional and bibliographic listings; this does not constitute a review of every cited paper in full.
