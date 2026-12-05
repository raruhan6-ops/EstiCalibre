# EstiCalibre — Retrospective Preparation QA

**Date:** 2026-12-05  
**Scope:** schema/derived-data validation only; no model fitting, tuning, interval calibration, metrics, or test-result inspection.

## 1. Dataset schema availability

- **COCOMO81 / COC-R1** — n=63; 17 feature(s); missing columns: none. Execution: Blocked pending rights and project-32 version gates.
- **COCOMO81 / COC-S1** — n=63; 17 feature(s); missing columns: none. Execution: Blocked pending rights and project-32 version gates.
- **COCOMO81 / COC-S2** — n=63; 16 feature(s); missing columns: none. Execution: Blocked pending rights and project-32 version gates.
- **China / CHN-R1** — n=499; 1 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.
- **China / CHN-R2** — n=499; 5 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.
- **China / CHN-S1a** — n=499; 4 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.
- **China / CHN-S1b** — n=499; 8 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.
- **Desharnais / DES-R1** — n=81; 3 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.
- **Desharnais / DES-R2** — n=81; 4 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.
- **Desharnais / DES-S1-CC** — n=81; 5 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.
- **Desharnais / DES-S1-IMP** — n=81; 5 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.
- **Desharnais / DES-S2** — n=81; 2 feature(s); missing columns: none. Execution: Disabled pending source formula resolution.
- **NASA93 / NASA-R1** — n=93; 17 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.
- **NASA93 / NASA-S1** — n=93; 20 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.
- **NASA93 / NASA-S2** — n=93; 16 feature(s); missing columns: none. Execution: Eligible after protocol v0.5 approval.

## 2. Desharnais derived copy

A separate derived copy was created at `Desharnais_analysis_sentinel_recoded_v0.1.csv`. It preserves all 81 rows and all 13 source columns, and changes only the five documented `-1` sentinel cells (TeamExp projects 38/44; ManagerExp projects 38/66/75) to missing. The original `Desharnais.csv` was not modified. Complete cases across the two experience fields remain 77.

## 3. SHA-256 fingerprints

- `china.arff` — `ae9df9c52c5bc5ba03b9732ecc159093f0c500ffa0f3d8260ddd7350f0a22c58`
- `nasa93.arff` — `bcc97ecc9ab3f0f05da692075288d682478866bf8a7bb2b779b6b8de617d41d5`
- `COCOMO-81.csv` — `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78`
- `Desharnais.csv` — `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64`
- `Desharnais_analysis_sentinel_recoded_v0.1.csv` — `112483804e33363f8e4167b73e9234099669e43e39a9e29d7d53a6d2190e1887`

## 4. Execution boundary

This check confirms that the proposed feature names exist in the available local schemas. It does not establish measurement timing, clear COCOMO81 rights, resolve project-32 primary-source verification, authorize model fitting, or freeze protocol v0.5.
