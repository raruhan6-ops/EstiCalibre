# Supplementary material for the combined manuscript

Built by `../make_supplement.py` from the run outputs. Aggregates only; no per-unit rows.

| File | Content |
|---|---|
| `S1_study1_point_accuracy_by_panel.csv` | Study 1 point accuracy for every panel, model and target scale: median and mean MAE, median MdAE and RMSE over the ten holdout seeds. Units are each dataset's own effort unit. |
| `S2_study1_intervals_by_panel.csv` | Study 1 interval results for every panel, model, scale, method (split conformal, quantile regression, CQR) and nominal level: median, minimum and maximum PICP, and median MPIW, NMIW and interval score over seeds. |
| `S3_run_provenance.csv` | For every run reported in the paper (11 Study 1 panels, the China training-size run and the Study 2 to 4 full runs): data file, protocol and configuration SHA-256 hashes, code commit, software versions and output-file hashes. Long format: one row per run and field. |

Post hoc checks added after review (project-level bootstrap, seen and unseen projects, A\* coefficients, importance of identifiers) are in `../posthoc_review/`, built by `../posthoc_review_checks.py`. The sign-flip permutation check of the Table 7 p-values is `../posthoc_review/table7_permutation_pvalues.csv`, built by `../posthoc_pvalue_check.py`.
