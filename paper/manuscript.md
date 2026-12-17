---
title: "Beyond Visible Liquidity: Predicting Order Book Dynamics Using Market-by-Order Data"
subtitle: "The Limits of Order-Level Predictability Under Aggregation and Execution Latency"
author: "Zep Marinc"
date: "December 2026"
geometry: "margin=22mm"
fontsize: 10pt
documentclass: article
papersize: a4
colorlinks: true
linkcolor: NavyBlue
urlcolor: NavyBlue
header-includes:
  - \usepackage{booktabs}
  - \usepackage{microtype}
  - \usepackage{xurl}
  - \usepackage{float}
  - \floatplacement{figure}{H}
  - \setlength{\tabcolsep}{4pt}
  - \renewcommand{\arraystretch}{1.12}
  - \setlength{\emergencystretch}{2em}
---

BSc student in Econometrics & Data Science at Vrije Universiteit Amsterdam. This is a personal independent project, not an official university publication.

Independent research working paper, December 2026. Not peer reviewed. Prepared with substantial AI assistance; see the Declaration of AI Assistance. The author is solely responsible for the content.

> **Data availability.** Only aggregate research statistics are presented; underlying market data are not distributed. Applicable data-provider and exchange terms remain in force (see Data Availability).

---

## Abstract

Does knowing the individual orders that make up a displayed price level improve forecasts beyond what the level's aggregate state already says? We study this question in CME E-mini Nasdaq-100 (NQ) futures using full market-by-order (MBO) data for 15 regular trading sessions in October and November 2026 (approximately 531 million messages as logged; 402.4 million in the November sample). We reconstruct displayed queues and audit our FIFO allocation against observed passive fills: 97.43% agreement under the original criterion, which fails on every day, and 99.998% under a revised conditional criterion that covers 96.75% of contested events. We then evaluate one chain of increasingly downstream tasks.

At the order level, composition features reduce log loss for initial wall-cohort fills by 5.44% in an initially frozen October-to-November evaluation, improving on all ten November days. Ablations on the reused November sample attribute about 98% of the order-level gain over a strong temporal baseline to queue position and order age. Much of this is expected under FIFO priority. A within-level permutation of age inputs removes, on average, the 1.19% withdrawal-proxy gain that age adds to a queue-adjusted model. Because the permutation breaks the FIFO age–queue relationship, it does not isolate order-specific information.

The gain largely disappears in aggregate. Composition features reduce continuous ranked probability score (CRPS) for one-second future depth at relative liquidity walls by 0.32% in a task-specific frozen November evaluation. The pre-specified retained-depth confirmation at levels with at least ten contracts fails its criteria despite a 1.81% mean loss reduction. Conditional breakout prediction after contact does not beat a historical-frequency benchmark (−0.16% log-loss change; AUC 0.515). At one second after a wall is first observed, 62.6% of its eventual contacts and 42.8% of the resulting reactions have already occurred. None of twelve stylized passive-execution configurations is profitable over five days. These are limits for the tested models, instrument and period, not a general impossibility result.

**Keywords:** market microstructure; limit order book; market-by-order; queue priority; probabilistic forecasting; proper scoring rules; execution latency; negative results.

---

## 1. Introduction

A limit order book can be observed at two levels of granularity. Market-by-price (MBP) data report the total displayed quantity and order count at each price. Market-by-order (MBO) data report every individual order, with its identifier, size and the sequence of events that affect it. Two price levels with the same displayed quantity can differ greatly in composition: one large order or many small ones, orders resting for minutes or orders placed milliseconds ago. A natural hypothesis is that this composition contains information about how liquidity will evolve and, ultimately, about price.

This paper tests that hypothesis along a chain of tasks that move progressively further from the individual order:

1. **Order level.** Will a specific resting order be filled, or withdrawn, within one second?
2. **Level depth.** What is the distribution of displayed depth at a fixed price one second ahead?
3. **Price reaction.** If the market reaches a relatively large resting level, will price trade through it?
4. **Execution.** Can stylized passive order policies informed by this structure produce positive net payoffs under realistic latency?

The results follow a consistent pattern. Order composition is clearly informative at the first step, mostly through queue position and order age. Its incremental value becomes small at the second step, is not detectable at the third, and is not demonstrated at the fourth. The main contribution is to quantify this attenuation on a single, carefully reconstructed dataset, under a validation design that separates development, initially frozen, reused and task-specific confirmation samples, and to report the failed confirmations rather than replace them with post-hoc alternatives.

We do not claim a new microstructure model. That queue position governs fill probability under price–time priority is well established. The value of the study lies in the measurement and in the discipline of the evaluation.

**Research history.** The project began as a search for short-horizon directional trading signals: queue imbalance, liquidity "walls" and "vacuums", round-number stop-loss cascades, native icebergs and ES–NQ lead-lag. None produced positive net payoffs after costs and a one-second latency. Those exploratory analyses are summarized in Appendix D and are not part of the confirmatory evidence. The research then turned to the narrower question addressed here.

---

![Predictive gains across selected tasks. Points show individual daily relative loss reductions; diamonds show equal-day mean loss reductions. Comparisons use different baselines and losses, not a common information measure.](../figures/research_overview.pdf){width=85%}

## 2. Related literature

**Order book dynamics.** Biais, Hillion and Spatt (1995) document empirical regularities in order flow conditional on book state. Cont, Stoikov and Talreja (2010) model the book as a continuous-time queueing system with state-dependent event rates. Cont and de Larrard (2013) derive price dynamics from queue depletion in a Markovian limit order market. Huang, Lehalle and Rosenbaum (2015) introduce the queue-reactive model, in which order arrival, cancellation and execution intensities depend on queue sizes. Our depth forecasts condition on similar state variables but use supervised conditional-distribution models rather than a calibrated queue-reactive simulator. Gould et al. (2013) and Bouchaud et al. (2018) provide comprehensive surveys.

**Order flow and short-horizon prices.** Cont, Kukanov and Stoikov (2014) relate order flow imbalance at the best quotes to contemporaneous price changes. Gould and Bonart (2016) show that queue imbalance predicts the direction of the next mid-price move. Sirignano (2019) applies deep learning to limit order book prediction. Our aggregate baselines include imbalance and order-flow features motivated by this work.

**Execution probability and queue position.** Lo, MacKinlay and Zhang (2002) model limit-order execution times with survival methods. Maglaras, Moallemi and Wang (2022) estimate fill probabilities with deep learning. Moallemi and Yuan analyse the value of queue position. Yao and Ye (2018) show how queue position and speed interact when tick constraints ration queues. Our order-level results are consistent with this literature and should be read as a quantification in CME NQ, not as a new finding that queue position matters.

**Order lifetimes and speed.** Hasbrouck and Saar (2009) document "fleeting" limit orders cancelled within seconds, and Hasbrouck and Saar (2013) study low-latency trading. The steep decline of withdrawal rates with order age in our data (Section 5.3) is in line with this evidence.

**Forecast evaluation.** We use strictly proper scoring rules (Gneiting and Raftery, 2007) and assess calibration as advocated by Gneiting, Balabdaoui and Raftery (2007). Day-level paired loss differences follow the logic of Diebold and Mariano (1995), implemented as exact sign-flip tests because there are only ten evaluation days.

---

## 3. Data and order book reconstruction

### 3.1 Data

The instrument is CME E-mini Nasdaq-100 futures, Databento continuous symbol `NQ.v.0` in dataset `GLBX.MDP3` (instrument ID 261401; front contract NQZ6 throughout the sample, so no roll occurs). The tick size is 0.25 index points, worth $5.00 per contract. Analysis is restricted to 09:30–16:00 New York time.

| Block | Dates (2026) | Days | MBO records | Sampled order observations | Fixed-price observations |
|---|---|---:|---:|---:|---:|
| October | 12–16 Oct | 5 | ≈128.4 m (as logged) | 760,417 | 48,600 |
| November | 2–6, 9–13 Nov | 10 | 402,355,774 | 1,125,127 | 97,200 |
| Total | | 15 | ≈530.8 m (as logged) | 1,885,544 | 145,800 |

The October record count comes from processing logs and is not independently recounted in the released evidence. The sampling units differ by task and contain repeated orders and overlapping price levels. They are not independent observations. All inference uses the trading day as the unit (Section 4.3).

Four months of one-second BBO data for ES and NQ (August–November 2026) were used for market selection and the exploratory analyses in Appendix D.

### 3.2 Event replay

The book engine keeps a map from order ID to (side, price, displayed size) and sorted per-side price levels with aggregate quantity and order count. Add (`A`), cancel (`C`), modify (`M`) and clear (`R`) messages update the book. Trade (`T`) and fill (`F`) messages are kept as evidence of execution but are not deducted from displayed depth a second time, consistent with Databento's normalized MBO semantics for this feed. Messages are grouped into exchange events by the `F_LAST` flag. A feature sampled at time τ uses only events completed strictly before τ. The daily book is initialised from Databento's synthetic snapshot. Ages of orders that originate from the snapshot are left-censored and flagged.

**BBO consistency.** On all 15 days, the reconstructed best bid and ask (price, size and order count) match Databento's separately supplied one-second BBO series on every compared field. This checks internal consistency with another product built from the same feed. It does not independently verify the deep book or individual order positions.

### 3.3 Queue priority and the FIFO allocation audit

We extend the engine with explicit queue priority. An order keeps its priority under a size reduction and loses it after a price change or size increase. A refresh heuristic sends an order to the back of the queue when its full displayed quantity is filled and the same order ID is replenished at the same price within the same event. This is a refresh heuristic motivated by displayed-quantity replenishment; it is not proof of native iceberg identity. The heuristic infers mechanics from observed events. It does not identify hidden quantity or participants.

To test the reconstructed priority, we predict, for each trade event that executes against several resting orders at one price ("contested" events), which orders should be filled under pure FIFO. We compare that prediction with the passive fills that are actually observed.

| Queue audit (15 days) | Value |
|---|---:|
| Trade events | 5,260,580 |
| Eligible events | 4,853,855 |
| Contested events | 797,798 |
| Exact contested matches | 777,698 |
| Original contested agreement (equal-day / pooled) | 97.427% / 97.481% |
| Days passing the original 99% criterion | **0 / 15** |
| Conditional events (no same-event unfilled full cancellation) | 772,399 |
| Conditional coverage (equal-day) | 96.749% |
| Conditional agreement (equal-day) | 99.998% |
| Days passing the conditional criterion | 15 / 15 |
| Retrospective agreement after same-event cancel reconciliation | 99.943% |
| Discrepancies reconciled / unexplained | 19,656 / 444 |
| Refresh events (same-size) | 77,977 (63,381) |

The original criterion was specified first, and it fails on every day. The conditional criterion was defined **after inspecting the first pilot day**. It excludes events in which a same-event cancellation of an unfilled order makes the message sequence ambiguous for a simple FIFO allocation. Retrospective reconciliation uses information from within the same event and is a characterization step for the engineering check, not an input to any forecasting feature. The 99.998% figure is therefore always reported together with the original agreement and the coverage denominator. It is not a measure of full-book accuracy.

---

![Event denominators in the FIFO audit. The conditional subset is selected retrospectively.](../figures/fifo_validation.pdf){width=85%}

## 4. Evaluation design

### 4.1 Evaluation chronology

The study evaluates in stages. The stages have different evidential status and are never pooled.

| Code | Stage | Fit on | Evaluated on | Status |
|---|---|---|---|---|
| D | Order/wall development | Oct, expanding window | later Oct days | Development |
| F1 | Initially frozen order and wall models | Oct 12–16 | Nov (first use) | **Frozen, independent** |
| R | Strong-baseline and queue-adjusted ablations | Oct | Nov (reused) | Reused holdout, exploratory |
| D2 | Depth and breakout development | Oct, expanding window | later Oct days | Development |
| F2 | Frozen depth and breakout confirmation | Oct | Nov | Task-specific frozen; dates previously used for other tasks |
| P | Age permutation | — (no refit) | Nov predictions from R | Diagnostic |

For F1 and F2, models, preprocessing, thresholds and acceptance criteria were recorded with SHA-256 checksums before scoring. These are local records, not external preregistration.

### 4.2 Scoring rules

For a binary outcome $y_i \in \{0,1\}$ with forecast $p_i$, log loss is $L_i = -y_i\log p_i - (1-y_i)\log(1-p_i)$ and the Brier score is $(p_i-y_i)^2$. ROC AUC measures ranking only. For a forecast distribution represented by $M$ equally weighted scenarios $x_1,\dots,x_M$ and realisation $y$,

$$\mathrm{CRPS}(F,y)=\frac1M\sum_{m=1}^{M}|x_m-y|-\frac1{2M^2}\sum_{m,n}|x_m-x_n|,$$

which reduces to absolute error for a point forecast. The loss scores are negatively oriented; AUC is positively oriented. The relative loss reduction is

$$\Delta\% = 100\,\frac{\bar L_0-\bar L_1}{\bar L_0},\qquad \bar L_k=\frac1D\sum_{d=1}^{D} L_{k,d},$$

where $L_{k,d}$ is the mean loss of model $k$ on day $d$. Reductions for different targets and scoring rules are not comparable as information quantities. We present them side by side only to describe attenuation.

### 4.3 Inference

Observations within a day are strongly dependent: repeated orders, overlapping horizons, shared market state. We therefore use the daily loss difference $\delta_d=L_{0,d}-L_{1,d}$ as the unit and report (i) the number of improving days, (ii) the paired $t$ statistic as an effect-size summary, and (iii) the exact two-sided sign-flip reference p-value over all $2^{10}$ sign assignments. With ten days the smallest attainable p-value is $2/1024 \approx 0.002$. Exact calibration requires joint sign symmetry of paired differences under the null, not merely exchangeability. Serial dependence and sample reuse make this a descriptive reference calculation, not confirmatory inference.

Confirmation criteria in F2 are **practical decision thresholds** fixed in advance (a mean improvement of at least 2% and at least eight of ten days with ≥2% daily improvement for retained depth, or strictly positive daily improvement for breakout). They are not significance tests. Failing them does not establish a zero effect, and passing them would not have established significance.

---

## 5. Order-level prediction

### 5.1 Targets

At each sampled decision time, resting orders at the touch and up to four ticks behind are followed for one second.

- `any_fill`: an observed fill against the sampled order at its original side and price.
- `withdrawal_proxy`: the order is no longer present at its original side and price, with no fill observed through an additional 100 ms buffer. This includes repricing and is **not** a pure cancellation indicator.
- `any_initial_fill` (wall cohort): at least one order ID in the cohort resting at the opposing best quote, with at least five contracts at the decision time, receives a fill within one second. This is not complete depletion.

Sampling resting orders at fixed times over-represents long-lived orders (length-biased sampling). Snapshot-origin ages are lower bounds.

### 5.2 Nested feature families

| Model | Adds |
|---|---|
| M0 BASE | side, distance, spread, imbalance, signed OFI, momentum, volatility, level quantity and count, time of day |
| M1 ORDER | order size, share of level volume |
| M2 TIME | trailing quote state, quote changes, occupancy, returns, OFI, volatility |
| M3 QUEUE | orders and volume ahead, volume behind, rank fraction, front-of-queue flag |
| M4 AGE | order age, snapshot origin, priority age, priority-snapshot flag |
| M5 FULL | modification count, previously reduced and filled volume |

Models are logistic regression (standardized inputs) and histogram gradient boosting (learning rate 0.05, 150 iterations, 15 leaves, minimum leaf size 100, L2 = 1, seed 42, no early stopping). Inputs are explicitly allowlisted. Identifiers and future quantities are excluded.

### 5.3 Results

**Initially frozen evaluation (F1).**

| Comparison | Baseline LL | L3 LL | Δ% | Days improved | Sign-flip p |
|---|---:|---:|---:|---:|---:|
| Wall initial fill: L3 vs BASE | 0.55699 | 0.52671 | 5.435 | 10/10 | 0.002 |
| Wall initial fill: L3 vs FLOW | 0.55021 | 0.52671 | 4.270 | 10/10 | 0.002 |

The paired daily $t(9)$ for LEVEL3 vs BASE is 9.6, with a mean daily log-loss reduction of 0.030 (95% CI 0.023–0.037). This is the only confirmatory result in the paper that comes from a sample untouched by any earlier analysis in the project.

**Reused-holdout ablations (R, exploratory).** A stronger temporal baseline reduces, but does not remove, the wall-fill gain: TIME → TIME+L3 gives 2.666% (boosting) and 4.088% (logit), both 10/10 days. For individual orders (boosting, all levels):

| Step | `any_fill` LL | `withdrawal_proxy` LL |
|---|---:|---:|
| M2 TIME | 0.237243 | 0.572937 |
| M3 QUEUE | 0.232864 | 0.559997 |
| M4 AGE | 0.228802 | 0.553344 |
| M5 FULL | 0.228593 | 0.552959 |
| TIME → FULL, Δ% | 3.646 | 3.487 |
| Share of TIME → FULL gain from QUEUE + AGE | 97.6% | 98.1% |
| FULL vs AGE, Δ% (days) | 0.091 (10/10) | 0.070 (10/10) |

Queue position and age account for nearly all of the incremental improvement. Detailed modification and fill history adds less than 0.1%. Under FIFO matching, a fill-probability effect of queue position is largely mechanical: fill probability is affected by the volume traded at its price and the volume ahead of it, including cancellations, priority changes and potential hidden liquidity. The empirical contribution here is the measured incremental predictive gain, not an identification of non-mechanical causal effects.

![Nested boosting feature families on the reused November sample.](../figures/feature_ablation.pdf){width=85%}

### 5.4 Age diagnostic (P)

Adding age to the queue-adjusted withdrawal model reduces log loss by 1.188% (0.559997 → 0.553344), on all ten days (sign-flip p = 0.002). To probe this, the four age variables are permuted jointly **in the test inputs only** within groups of identical date, timestamp, side and price, for 20 seeds. Queue features, targets and the fitted model are unchanged. On average 64% of age tuples change.

| Withdrawal model | Log loss | AUC | Brier |
|---|---:|---:|---:|
| M3 QUEUE | 0.559997 | 0.692200 | 0.188955 |
| M4 AGE | 0.553344 | 0.705611 | 0.186450 |
| M4, permuted age (mean of 20 seeds) | 0.560070 | 0.694130 | 0.189130 |

Averaged over days, the permuted model is 0.013% worse than M3. All 20 seeds are worse than M4. The permuted model retains part of the gain on 4 of 10 days, most visibly 5 November (+1.60% of +2.50%).

**Interpretation and limits.** Under FIFO, priority rank within a level is monotone in priority time. A within-level permutation therefore produces input combinations that cannot occur, such as an order at the front of the queue carrying the youngest priority. The loss increase may reflect the model's response to off-manifold inputs rather than the removal of order-specific information. Moreover, given a level's age distribution and an order's rank, its priority age is largely recoverable by sorting under strict FIFO; order age need not equal priority age. The age gain may therefore reflect level-wide timing information (how long the front order has rested, inter-arrival gaps) as much as anything specific to the order. The diagnostic shows that the fitted model depends on the **joint, FIFO-consistent configuration** of age and queue position. It does not show that information resides in the assignment of age to a particular order, and it supports no inference about participant identity or causal effects of age. Separating these explanations would require a refitted comparison with level-aggregate age features, which was not run.

Descriptively, the unadjusted withdrawal-proxy rate falls from 82.2% for orders younger than 100 ms to 40.7% for orders at least 30 s old, consistent with the literature on fleeting orders. These are equal-day subgroup means affected by length bias, not hazards.

---

![Sensitivity to off-manifold age inputs. Positive values indicate improvement relative to M3.](../figures/age_permutation.pdf){width=85%}

## 6. Probabilistic forecasts of future depth

### 6.1 Design

Every 24 seconds after the first minute of the session, the five price levels one to five ticks behind each side's best quote are fixed and followed. A **relative wall** is a level with a full trailing history, at least five contracts, and depth at or above the 95th percentile of the previous 150 observations for its side and distance (causal; ties mean the subset is not exactly 5%). **Absolute** groups use initial depth of at least 10, 20 or 40 contracts. In October there are 3,972 relative walls and only 21 levels with at least 40 contracts. The 40-contract group is too sparse to analyse.

Future depth $D_{p,t+h}$ is decomposed as

$$R_{p,t,h}=\sum_{i\in\mathcal C_{p,t}}\min(q_{i,t},\,q_{i,t+h})\,\mathbf 1\{i\ \text{at original side and price at } t+h\},\qquad N_{p,t,h}=D_{p,t+h}-R_{p,t,h},$$

where $\mathcal C_{p,t}$ is the initial cohort. $R$ is retained initial-cohort volume (endpoint matching by ID, not uninterrupted survival) and $N$ is other or excess depth.

### 6.2 Models

The **aggregate** feature set contains current depth, order count, recent quote and flow history, distance, time of day and the ten-level depth profile. All of it is constructed from MBO data, so the comparison is an ablation of MBO-derived information, not of two commercial feeds. The **L3** set adds largest-order share, quantity-weighted priority age, old-priority share, snapshot-priority share, front-order size and front-order priority age.

Two model classes are used. (i) Quantile gradient boosting for 19 quantiles (0.05–0.95), sorted to prevent crossing, rounded to non-negative integers and scored as an equally weighted discrete distribution. (ii) An Extra Trees forest (64 trees, depth 12, minimum leaf 80, feature fraction 0.8) used as a conditional scenario generator. For the joint model, each test point draws eight training donors per tree from its leaf. The tree partition is fitted to standardized retained fraction and log other-depth. Each sampled donor supplies its original retained fraction and other-depth; the fraction is rescaled to the current starting depth, giving 512 paired scenarios that satisfy $D=R+N$. This preserves within-donor dependence between components. It is not a dynamic simulator across horizons or levels.

### 6.3 Development results (D2, October)

| One-second total depth, relative walls | CRPS |
|---|---:|
| Persistence | 3.4106 |
| Conditional empirical distribution | 2.2145 |
| Direct aggregate forest | 2.1655 |
| Aggregate quantile GBM | 1.9273 |
| L3 quantile GBM | 1.9263 |
| Joint aggregate forest | 1.8441 |
| Joint L3 forest | 1.8353 |

Nearly all improvement over persistence (46% for the joint L3 forest) comes from the aggregate representation. L3 features add 0.053% (quantile GBM) and 0.479% (joint forest), below the 2% practical threshold set for the project. In the secondary subgroup of levels with at least ten contracts, L3 improved retained-volume CRPS by 2.747% on all three development test days. That subgroup became the pre-specified confirmation hypothesis.

![October development results. CRPS is measured on the same relative-wall task.](../figures/liquidity_forecasting.pdf){width=85%}

### 6.4 Frozen confirmation (F2, November)

October-trained forests were applied to November without refitting.

| Population / component | Aggregate CRPS | L3 CRPS | Δ% | Days > 0 | Sign-flip p |
|---|---:|---:|---:|---:|---:|
| Relative walls / retained | 1.2447 | 1.2382 | 0.519 | — | — |
| Relative walls / other | 0.8573 | 0.8587 | −0.162 | — | — |
| Relative walls / total | 1.4733 | 1.4686 | 0.319 | 8/10 | 0.137 |
| **Depth ≥ 10 / retained (primary)** | **4.0907** | **4.0167** | **1.811** | **7/10** | **0.115** |
| Depth ≥ 10 / total | 4.1070 | 4.0468 | 1.466 | — | — |

**The primary confirmation fails.** The mean improvement is below 2%, and only six of ten days reach the 2% daily threshold, against a required eight. The subgroup contains 478 level observations in total, between 12 and 105 per day, so equal-day weighting gives a 12-observation day the same weight as a 105-observation day. The frozen models also under-predict retained depth in this subgroup (actual equal-day mean 8.92 contracts vs forecasts of 6.59 aggregate and 6.88 L3), which is consistent with distribution shift or model misspecification. The positive mean is reported descriptively. Following the stopping rule, no alternative subgroup, threshold or horizon was evaluated afterwards.

---

## 7. Contact and price reaction

### 7.1 Event labels

From each fixed-price observation, the first event within ten seconds is classified as **contact** (the own-side best quote reaches the level, or a direction-consistent trade prints at it), **disappearance**, **bypass** or **none**. Simultaneous events are resolved by an explicit precedence rule; no within-event causal order is inferred. Conditional on contact, a five-second window records **breakout** (a direction-consistent trade beyond the level), **rejection** (a four-tick mid-price move away from the contact mid-price) or **consolidation**. The asymmetry between the 1-tick breakout and 4-tick rejection definitions is a design choice that drives the base rates. Immediate-through events count as breakouts in the pre-contact task and are excluded from the at-contact task.

In October, 3,253 of 3,972 relative walls (81.9%) are contacted. Of these, 1,910 are breakouts, 38 immediate-through, 1,239 rejections and 66 consolidations. Contact is often quote-only and does not imply execution against the initial cohort.

### 7.2 Frozen confirmation (F2)

The pre-contact model B6 combines aggregate and composition features with summaries of the joint L3 depth forecasts. All training-day forecast summaries come from earlier days. B6 was fixed in the protocol as the full-information challenger, not selected as the best October model. The null is a smoothed historical frequency pooled over positive training levels.

November relative-wall sample: 7,530 observations; 6,498 contacts.

| Metric | Null | B6 |
|---|---:|---:|
| **Conditional breakout log loss (primary)** | **0.68524** | **0.68631** |
| Conditional breakout AUC | 0.500 | 0.515 |
| Mean predicted / actual conditional breakout rate | 0.588 / 0.567 | 0.565 / 0.567 |
| Unconditional breakout log loss | 0.69297 | 0.69412 |
| Contact log loss (descriptive) | 0.39832 | 0.38015 |
| Contact AUC (descriptive) | 0.500 | 0.635 |

**The primary confirmation fails.** B6 is 0.156% worse than the null and improves on 4 of 10 days (sign-flip p = 0.73). The null over-predicts the breakout rate, yet B6 still has higher loss despite better mean calibration. The additional features did not improve conditional log loss in this sample despite closer mean calibration; this does not establish an absence of signal.

The contact improvement is measured against a constant forecast. Whether price reaches a level one to five ticks away within ten seconds is largely determined by distance and recent volatility, and the frozen November test has no matched distance/volatility first-passage benchmark. October development did include a simpler distance/volatility-containing feature model. The contact result is therefore descriptive. It is not evidence of information in order composition. The same applies to the four-class joint log loss (0.9769 vs 0.9996), whose improvement is primarily associated with better contact prediction.

A separate October development test conditions on the state at the contact event (immediate-through excluded). The full model reaches AUC 0.503 and log loss 0.7065, against 0.6787 for the conditional null.

---

![Daily confirmation losses relative to frozen baselines. Both pre-specified tests failed.](../figures/november_validation.pdf){width=85%}

## 8. Latency and stylized execution

### 8.1 Timing of contacts and reactions

Among the 3,253 October relative-wall contacts, the median time from first observation to contact is 481 ms.

| Delay after first observation | Contacts already occurred | Reactions already resolved |
|---:|---:|---:|
| 10 ms | 5.4% | 0.2% |
| 100 ms | 27.4% | 5.8% |
| 500 ms | 50.9% | 25.9% |
| 1 s | 62.6% | 42.8% |

In the at-contact sample, about 88% of reactions resolve within one second of contact. These are observed timing distributions in this sample. They are not measurements of other participants' speed or of signal half-lives.

![Observed reaction and contact timing among October relative-wall contacts.](../figures/execution_latency.pdf){width=85%}

### 8.2 FIFO counterfactual simulator

Hypothetical one-contract passive orders are evaluated at 4,860 sampled opportunities over five October days. An order becomes eligible only if its price is still at the own best quote after a one-second entry delay. Eligible orders join the back of the reconstructed queue and are tracked against the actual orders ahead of them. Cancellation latency is one second, the exit decision is at signal + 8 s, and a marketable exit follows at signal + 9 s. Costs are $5 round trip, plus a separate $5 stress scenario. Three fill-evidence rules are used: **touch**, **queue witness** (primary) and **trade-through**. Ambiguous cases are treated as unfilled. Virtual orders do not alter the historical book, and market impact is not modelled.

| Queue-witness policy | Eligible | Fills | Ambiguous | Net P&L ($) | Stressed ($) |
|---|---:|---:|---:|---:|---:|
| Cancel after 250 ms | 546 | 186 | 175 | −1,165 | −2,095 |
| Cancel after 1 s | 546 | 221 | 190 | −1,990 | −3,095 |
| Leave for 5 s | 546 | 251 | 205 | −2,120 | −3,375 |
| Spread ≥ 2 ticks, cancel after 1 s | 507 | 209 | 176 | −1,855 | −2,900 |

All twelve policy and evidence combinations have negative total net P&L, with one or two positive days out of five each. Only about 11% of opportunities pass the arrival rule. The number of ambiguous cases is close to the number of fills, so the "ambiguous = unfilled" convention is material and is not demonstrably conservative for P&L. With at most 340 fills, the results show **no evidence of profitability**. They do not show that passive execution is unprofitable in general. The archived run protocol lists only the final date because the daily runner overwrote it. The five dates are recorded in the simulator source and the per-day result tables.

---

![Pooled simulated net payoffs under the tested execution rules; not actual fills.](../figures/execution_performance.pdf){width=85%}

## 9. Discussion

**What the evidence supports.** (i) MBO-derived composition features improve one-second order-level forecasts out of sample, with the strongest evidence from the initially frozen wall-cohort evaluation (5.4%, 10/10 days). (ii) Almost all of the order-level gain over a strong temporal baseline comes from queue position and age, which is largely expected under FIFO priority. (iii) In this sample, the incremental value of composition features for aggregate one-second depth is small (0.05–0.5% in development, 0.32% in frozen confirmation), and the pre-specified larger-wall hypothesis was not confirmed. (iv) The tested models do not predict conditional breakouts better than a historical frequency. (v) Much of the reaction process completes within the one-second latency assumed for execution.

**Possible explanations**, which these experiments do not identify separately: idiosyncratic order-level behaviour averages out under aggregation; cancellations respond to common shocks; new liquidity arrives during the horizon; and the outcome at a level is dominated by aggressive flow that the book does not yet contain. The decomposition and the permutation are consistent with these explanations but do not establish them. They also do not establish participant identity, causal age effects or the variance share of future aggressive flow.

**Limitations.**
1. One instrument and fifteen days. The effective sample is the day, not the order.
2. The conditional queue criterion was defined post hoc and its reconciliation is retrospective. BBO checks use the same provider's feed.
3. Length-biased sampling, snapshot-censored ages and imperfect labels (the withdrawal proxy includes repricing; retention uses endpoint ID matching).
4. Holdout reuse: November is fully independent only for F1. F2 is task-specific. R and P are exploratory.
5. Practical thresholds are not significance tests, and sign-flip p-values assume exchangeable days.
6. Different tasks use different targets and losses, so the attenuation pattern is descriptive, not a formal measure of information loss.
7. Larger-wall subgroups are sparse and calibration shifts between months.
8. Execution is stylized: fixed latency, assumed costs, no impact, and material fill ambiguity.
9. End-to-end reproduction requires licensed data and private artifacts (Section 10).

---

## 10. Reproducibility

The repository contains selected original order book, queue-priority and refresh algorithms, FIFO audit logic, scoring, inference, sampled/event labels, decomposition and synthetic tests. The empirical supplement contains aggregate result tables; the underlying data are subject to applicable licensing terms. It does not contain raw or processed market data, fitted models, the full feature pipeline or the execution simulator. **The empirical results therefore cannot be fully reproduced from the public repository.** A reader can exercise the extracted algorithms on synthetic events and rescore the released day-level tables. Replaying a full vendor session requires additional private or user-supplied ingestion and sampling code. Model, protocol and source hashes are listed in Appendix C.

---

## 11. Conclusion

Knowing more about an individual resting order is not the same as knowing more about future aggregate depth, the reaction of price at a level, or an executable outcome. In this NQ sample, order composition improves one-second order-level forecasts, mostly through queue position and age. That advantage shrinks to a small effect for aggregate depth, is not detectable for breakouts after contact, and does not translate into profitable stylized execution. We report two failed pre-specified confirmations as such. The results support using order-level information where it demonstrably improves a well-defined task, and they caution against assuming that such gains propagate to downstream prediction or trading.

---

## Declaration of AI Assistance

This project was carried out by the author in sustained collaboration with two large language model systems: OpenAI's ChatGPT and Anthropic's Claude. AI assistance was substantial and is not limited to editing. Specifically:

- **ChatGPT** was the primary collaborator throughout the empirical phase. It proposed hypotheses and experimental designs, drafted most research code (including the reconstruction engine, feature construction, models and simulator), proposed statistical methods, interpreted results, drafted the initial manuscript and produced the preliminary source and evidence audits.
- **Claude** served mainly as a cross-model methodological reviewer at successive project stages. It critiqued plans and results, identified issues adopted by the author (for example the November MBO holdout requirement, queue-position confounding of order-age effects, the off-manifold nature of the age permutation and the weakness of the constant null for contact), recomputed headline statistics from the released result files, and drafted this revised manuscript and the repository documentation.
- **The author** set the research objectives and budget, coordinated the two systems by passing each one's proposals to the other for critical review, decided which recommendations to adopt or reject, ran all data acquisition and computational experiments locally, inspected the outputs, fixed the stopping criteria and froze the models before the confirmation tests.

**Cross-model review is not independent replication.** Claude's review was based on the source code, result files and documents supplied by the author. It did not replay raw data or run the fitted models. Agreement between AI systems is not evidence of correctness. Neither system is an author. The author is solely responsible for all claims, errors and omissions.


## Data availability

Data were obtained from Databento (CME Globex MDP 3.0, normalized). No raw data, order-level records, fitted models or row-level predictions are distributed. Only aggregate research statistics and performance figures are included. The underlying data remain subject to Databento and CME terms. No separate written clearance is asserted.

---

## References



- Biais, B., Hillion, P., & Spatt, C. (1995). An empirical analysis of the limit order book and the order flow in the Paris Bourse. *Journal of Finance*, 50(5), 1655–1689. [DOI](https://doi.org/10.1111/j.1540-6261.1995.tb05192.x)
- Bouchaud, J.-P., Bonart, J., Donier, J., & Gould, M. (2018). *Trades, Quotes and Prices: Financial Markets Under the Microscope*. Cambridge University Press.
- Cont, R., & de Larrard, A. (2013). Price dynamics in a Markovian limit order market. *SIAM Journal on Financial Mathematics*, 4(1), 1–25. [DOI](https://doi.org/10.1137/110856605)
- Cont, R., Kukanov, A., & Stoikov, S. (2014). The price impact of order book events. *Journal of Financial Econometrics*, 12(1), 47–88. [DOI](https://doi.org/10.1093/jjfinec/nbt003)
- Cont, R., Stoikov, S., & Talreja, R. (2010). A stochastic model for order book dynamics. *Operations Research*, 58(3), 549–563. [DOI](https://doi.org/10.1287/opre.1090.0780)
- Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics*, 13(3), 253–263. [DOI](https://doi.org/10.1080/07350015.1995.10524599)
- Geurts, P., Ernst, D., & Wehenkel, L. (2006). Extremely randomized trees. *Machine Learning*, 63, 3–42. [DOI](https://doi.org/10.1007/s10994-006-6226-1)
- Gneiting, T., Balabdaoui, F., & Raftery, A. E. (2007). Probabilistic forecasts, calibration and sharpness. *Journal of the Royal Statistical Society: Series B*, 69(2), 243–268. [DOI](https://doi.org/10.1111/j.1467-9868.2007.00587.x)
- Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association*, 102(477), 359–378. [DOI](https://doi.org/10.1198/016214506000001437)
- Gould, M. D., & Bonart, J. (2016). Queue imbalance as a one-tick-ahead price predictor in a limit order book. *Market Microstructure and Liquidity*, 2(2), 1650006. [DOI](https://doi.org/10.1142/S2382626616500064)
- Gould, M. D., Porter, M. A., Williams, S., McDonald, M., Fenn, D. J., & Howison, S. D. (2013). Limit order books. *Quantitative Finance*, 13(11), 1709–1742. [DOI](https://doi.org/10.1080/14697688.2013.803148)
- Hasbrouck, J., & Saar, G. (2009). Technology and liquidity provision: The blurring of traditional definitions. *Journal of Financial Markets*, 12(2), 143–172. [DOI](https://doi.org/10.1016/j.finmar.2008.06.002)
- Hasbrouck, J., & Saar, G. (2013). Low-latency trading. *Journal of Financial Markets*, 16(4), 646–679. [DOI](https://doi.org/10.1016/j.finmar.2013.05.003)
- Huang, W., Lehalle, C.-A., & Rosenbaum, M. (2015). Simulating and analyzing order book data: The queue-reactive model. *Journal of the American Statistical Association*, 110(509), 107–122. [DOI](https://doi.org/10.1080/01621459.2014.982278)
- Lo, A. W., MacKinlay, A. C., & Zhang, J. (2002). Econometric models of limit-order executions. *Journal of Financial Economics*, 65(1), 31–71. [DOI](https://doi.org/10.1016/S0304-405X(02)00134-4)
- Maglaras, C., Moallemi, C. C., & Wang, M. (2022). A deep learning approach to estimating fill probabilities in a limit order book. *Quantitative Finance*, 22(11), 1989–2003. [DOI](https://doi.org/10.1080/14697688.2022.2124189)
- Moallemi, C. C., & Yuan, K. (2017). *A model for queue position valuation in a limit order book*. Working paper, Columbia Business School. [Institutional record](https://business.columbia.edu/faculty/research/model-queue-position-valuation-limit-order-book)
- Sirignano, J. A. (2019). Deep learning for limit order books. *Quantitative Finance*, 19(4), 549–570. [DOI](https://doi.org/10.1080/14697688.2018.1546053)
- Yao, C., & Ye, M. (2018). Why trading speed matters: A tale of queue rationing under price controls. *Review of Financial Studies*, 31(6), 2157–2183. [DOI](https://doi.org/10.1093/rfs/hhy002)
- Databento documentation: MBO schema; GLBX.MDP3 dataset; order tracking example; MBO snapshot convention. [Documentation](https://databento.com/docs)

---

\clearpage

## Appendix A. Day-level results

| Date | ABS10 n | Aggregate CRPS | L3 CRPS | Contacts | Null LL | B6 LL |
|---|---:|---:|---:|---:|---:|---:|
| 20261102 | 72 | 3.9723 | 3.9754 | 668 | 0.6801 | 0.6834 |
| 20261103 | 79 | 3.7904 | 3.6375 | 871 | 0.6719 | 0.6662 |
| 20261104 | 37 | 3.9341 | 3.7286 | 744 | 0.6812 | 0.7006 |
| 20261105 | 21 | 4.8184 | 4.6928 | 351 | 0.7014 | 0.6903 |
| 20261106 | 12 | 4.5701 | 4.7152 | 424 | 0.7031 | 0.6926 |
| 20261109 | 62 | 3.4840 | 3.2694 | 729 | 0.6862 | 0.6815 |
| 20261110 | 23 | 3.7714 | 3.9372 | 528 | 0.6935 | 0.6972 |
| 20261111 | 105 | 2.9290 | 2.8922 | 746 | 0.6640 | 0.6683 |
| 20261112 | 32 | 5.0739 | 4.9008 | 704 | 0.6857 | 0.6878 |
| 20261113 | 35 | 4.5639 | 4.4178 | 733 | 0.6854 | 0.6952 |

| Date | Queue LL | Age LL | Permuted age LL |
|---|---:|---:|---:|
| 20261102 | 0.596227 | 0.591506 | 0.598821 |
| 20261103 | 0.601301 | 0.599843 | 0.606820 |
| 20261104 | 0.554620 | 0.547182 | 0.553510 |
| 20261105 | 0.446379 | 0.435215 | 0.439243 |
| 20261106 | 0.522767 | 0.515084 | 0.520388 |
| 20261109 | 0.591472 | 0.584121 | 0.592464 |
| 20261110 | 0.553340 | 0.544664 | 0.550889 |
| 20261111 | 0.599076 | 0.592907 | 0.602397 |
| 20261112 | 0.567578 | 0.561393 | 0.568075 |
| 20261113 | 0.567208 | 0.561527 | 0.568087 |

Additional day-level tables are included in the empirical supplement, with headline checks in `results/claims.json`.

## Appendix B. Label and feature specifications

See Sections 5.1, 5.2, 6.1 and 7.1 for feature families and label definitions. The public `blv/contact.py` and `blv/sampled_labels.py` preserve the original state-machine and sampled-label rules; full training features are not disclosed.

## Appendix C. Integrity record

| Item | Value |
|---|---|
| Frozen liquidity manifest SHA-256 | `81225e65d6cfc7a773b83abf11411ecf5` `4edd6ba41a5601f11c296d6e3076791` (concatenate) |
| Order/wall manifest source references | 11/11 match |
| Queue audit source references | 75/75 match |
| November confirmation: fresh independent holdout | false (recorded in protocol) |
| Models refitted for confirmation | false |

Hashes are local records. They are not external timestamps.

## Appendix D. Exploratory directional analyses (not confirmatory)

Exploratory results reported in the earlier project logs (not independently reverified from the released aggregate tables): next-mid-price queue imbalance (AUC ≈ 0.55; signal lost after 50 ms); 30-second return prediction (OOS R² < 0 against a zero forecast); liquidity vacuums (range effect largely explained by controls); static walls; round-number cascades (0/22 profitable days); native-iceberg reversals; ES–NQ lead-lag on one-second data (0 of 24 configurations positive); and an effective-liquidity directional model. These analyses guided the research but used the October development data repeatedly and carry no confirmatory weight.
