# Aggregated research evidence

Only day-level or aggregate result tables are included. These files are not raw market data. Underlying market data remain subject to applicable data-provider and exchange terms. No separate written clearance is asserted. Original archives remain private. The public tables are copied from supplied evidence files, with input hashes removed from CSVs. See `claims.json` for machine-checked headline metrics and `scripts/verify_results.py` for calculation logic.

- `fifo_audit.csv` ← `queue_priority_v3/audit_summary.csv`
- `frozen_wall_order_daily.csv` ← `holdout_v1/holdout_daily.csv`
- `order_ablation_daily.csv` ← `queue_adjusted_prediction_v1/daily.csv`
- `wall_ablation_daily.csv` ← `strong_baseline_v2/daily.csv`
- `age_placebo_daily.csv` ← `age_placebo_v1/primary_daily_comparison.csv`
- `age_strata.csv` ← `age_placebo_v1/age_strata.csv`
- `age_seed_summary.csv` ← `age_placebo_v1/seed_summary.csv`
- `depth_development.csv` ← `future_depth_v1/summary.csv`
- `depth_pit.csv` ← `future_depth_v1/pit_summary.csv`
- `depth_joint_daily.csv` ← `liquidity_decomposition_v1/cross_method_benchmark.csv`
- `depth_confirmation_daily.csv` ← `liquidity_confirmation_v1/depth_daily.csv`
- `reaction_confirmation_daily.csv` ← `liquidity_confirmation_v1/reaction_daily.csv`
- `latency.csv` ← `breakout_prediction_v1/latency_diagnostics.csv`
- `execution_totals.csv` ← `fifo_execution_v1/five_day_totals.csv`
- `november_reconstruction.csv` ← `holdout_v1/reconstruction_audit.csv`
