# Dataset Rights and Reuse Review

**Reviewed:** 2026-12-05<br>
**Scope:** Four core candidate datasets. Kitchenham remains separately on hold as documented in `analysis_protocol.md` and `kitchenham.md`.

This is a source-record review, not a legal opinion or independent verification of each uploader's chain of title. Record-level license metadata is documented per exact source; a public URL alone is not treated as a license. Do not redistribute a file unless the identified terms permit it.

| Dataset and local snapshot | Rights evidence | Current decision | Remaining action |
|---|---|---|---|
| China — `data/raw/china.arff`, DASE `chinaOriginal.arff` at commit `37945fbc20797ce85327dec10591051d7c0a1f6f`, and Zenodo record [268446](https://zenodo.org/records/268446) | Local ARFF is byte-identical to DASE `chinaOriginal.arff` (32,241 bytes; SHA-256 `ae9df9c52c5bc5ba03b9732ecc159093f0c500ffa0f3d8260ddd7350f0a22c58`). The cited DASE study includes China in its four-dataset CC0 statement; Zenodo 268446 also displays CC BY 4.0. | **Analysis cleared for the selected exact file** on the recorded DASE/CC0 and Zenodo/CC BY source bases. Preserve attribution and variant identity. | Preserve dated rights metadata and cite the DASE commit and Zenodo creator/DOI. Do not extend this to other China variants. |
| NASA93 — `data/raw/nasa93.arff`, DASE `nasa93.arff` at commit `37945fbc20797ce85327dec10591051d7c0a1f6f`, and Zenodo record [268419](https://zenodo.org/records/268419) | Local file is byte-identical to the DASE archive member (19,746 bytes; SHA-256 `bcc97ecc9ab3f0f05da692075288d682478866bf8a7bb2b779b6b8de617d41d5`; MD5 `6bfcb7491cb8c592a7e719a50e086167`). This MD5 matches Zenodo's listed `nasa93.arff`, whose Rights section displays CC BY 4.0. | **Analysis cleared for the exact `nasa93.arff` variant** under the recorded CC BY 4.0 deposit terms; attribute Tim Menzies and cite the DOI. | Preserve a dated Rights export and do not substitute `nasa93-dem.arff`. |
| COCOMO81 — `data/raw/cocomo81.csv`, pinned Derek Jones mirror commit `e3fbd4faa2a5aec94b06535369664c3ebbcbac39` | The mirror has no root `LICENSE`. The DASE first numeric block matches all 63x19 local CSV cells and has a root CC0 1.0 `LICENSE`. Menzies et al. (2007) identifies the 63-record COC81/Unbox data and characterizes it as part of a public-domain COCOMO-style source. | **HOLD — strong published public-domain characterization; exact rights-holder scope not formally confirmed.** | Obtain rights-scope clarification or a documented institutional/legal determination. The DASE match and 2007 paper are not themselves a formal grant from every upstream rights holder. |
| Desharnais — `data/raw/desharnais.csv`, pinned Derek Jones mirror commit `e3fbd4faa2a5aec94b06535369664c3ebbcbac39` | DASE commit `37945fbc20797ce85327dec10591051d7c0a1f6f` has a root CC0 1.0 `LICENSE`; the cited study explicitly includes its Desharnais data in the CC0 statement. Its full 81x12 ARFF matches every data cell in the local 81x13 CSV after dropping `id`, which equals `Project` for all rows. The supplied archive and individual file hashes were checked against the verification report. | **Cleared for analysis and publication of derived results on this DASE source-record basis; upstream-rights caveat remains.** | Cite the DASE commit and PROMISE provenance. Preserve the 80-versus-81 README discrepancy and sentinel handling. This is not independent title-chain verification. |

## Operational effect

- China and NASA93 have selected-file identity checks and documented rights bases: China is byte-identical to the DASE variant under the study's CC0 statement and also matches a Zenodo CC BY 4.0 deposit; NASA93 is byte-identical to the DASE file whose MD5 matches the Zenodo CC BY 4.0 `nasa93.arff`. Preserve variant-specific attribution. These rights decisions do not approve strict ex-ante features; measurement timing remains unresolved.
- COCOMO81 remains excluded from analysis/publication while exact rights-holder scope remains unconfirmed. Menzies et al. (2007) materially strengthens the public-domain characterization of COC81/Unbox but is not a formal grant. Desharnais analysis and derived-result publication are cleared through the content-identical DASE CC0 source, with the upstream-rights caveat; the local CSV's original mirror license remains unspecified.
- No dataset has been redistributed by this review. No model has been fitted and no test was run.

## Evidence checked

- China Zenodo record 268446, Rights section: CC BY 4.0 — <https://zenodo.org/records/268446>
- NASA93 Zenodo record 268419, Rights section: CC BY 4.0 — <https://zenodo.org/records/268419>
- COCOMO81 Zenodo record 268424, record description and Rights section — <https://zenodo.org/records/268424>
- Menzies, T., Jalali, O., Hihn, J., Baker, D., and Lum, K. (2007), *Software Effort Estimation and Conclusion Stability*, Appendix A, COC81 source and public-domain characterization — <https://citeseerx.ist.psu.edu/document?doi=2de9231bb09a00f6d4b9fda5abdfb5d5f416658a&repid=rep1&type=pdf>
- Feizpour et al. (2023) data availability statement distinguishes Unbox COC81 and Zenodo Coc81-dem — <https://doi.org/10.1002/smr.2569>
- Derek Jones collection repository and file inventory — <https://github.com/Derek-Jones/Software-estimation-datasets>
- Zenodo's guidance says reuse permission depends on the license shown in the record's Rights section and that Zenodo does not own user-uploaded content — <https://support.zenodo.org/help/en-gb/2-content/21-can-i-get-permission-to-use-a-specific-record>

## DASE snapshot verification (2026-12-04)

The supplied archive `DASE-37945fbc20797ce85327dec10591051d7c0a1f6f.zip` was available in Downloads and inspected directly. Its SHA-256 is `2d3716f29f4239ed8e65fa421429e7eafec760d1fc2ed5c058ac23e9749f7336` (46,863,593 bytes; 601 entries). Its root `LICENSE` is the CC0 1.0 Universal legal code (SHA-256 `6a1ee543e5282cd9061881edf462e6fdab181f328da71fc2c9a6950a80e94d01`); no nested `LICENSE`, `COPYING`, or `NOTICE` entries were present. I also verified the local China and NASA93 files against this archive: `china.arff` is byte-identical to `chinaOriginal.arff` (SHA-256 `ae9df9c52c5bc5ba03b9732ecc159093f0c500ffa0f3d8260ddd7350f0a22c58`); `nasa93.arff` is byte-identical to DASE's `nasa93.arff` (SHA-256 `bcc97ecc9ab3f0f05da692075288d682478866bf8a7bb2b779b6b8de617d41d5`, MD5 `6bfcb7491cb8c592a7e719a50e086167`). That NASA93 MD5 is the one Zenodo 268419 lists for its CC BY 4.0 `nasa93.arff` file.

### Desharnais

The pinned file `datasets/effortEstimation/desharnais_1_1.arff` has SHA-256 `6ab4d00a4c3158fbde3372a3f47336e78a8a437e1a9b8558b9074962d0d07430` and 81 rows x 12 attributes. I parsed its ARFF data and compared it with local `data/raw/desharnais.csv` (SHA-256 `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64`), excluding only the local `id` column. `id` equals `Project` in all 81 local rows. All 972 remaining cells match; there are zero mismatches.

The DASE file header describes the PROMISE data, donor Martin Shepperd, corrections by Dan Port with information from Barbara Kitchenham, original source as the 1989 Desharnais thesis, four incomplete projects, and `-1` missing-value sentinels. The cited study explicitly includes Desharnais among four DASE-retrieved datasets declared CC0. On this source-record basis, the equivalent Desharnais data are cleared for EstiCalibre analysis and publication of derived results. Retain the caveat that the upstream title/rights chain was not independently audited. The Derek Jones README's 80-row note remains a documented discrepancy; the verified full source has 81 rows, four incomplete (77 complete cases).

The reconciliation also confirms five `-1` sentinel cells: `TeamExp` is missing for projects 38 and 44; `ManagerExp` is missing for projects 38, 66, and 75. Thus 77/81 rows are complete; preserve all 81 raw rows and recode sentinels only in a derived analysis copy. `PointsNonAdjust = Transactions + Entities` in all 81 rows. The candidate adjustment formula `PointsNonAdjust × (0.65 + 0.01 × Adjustment)` is within 0.51 of stored `PointsAjust` for 80/81 rows; Project 66 has stored 309 versus calculated 310.62 (residual -1.62 before rounding). Preserve the source value, flag the anomaly, and do not recompute the field.

### COCOMO81

The pinned file `datasets/effortEstimation/coc81_1_1.arff` has SHA-256 `d921cf94be8ba6f376ae34e084adf48fc3c26624ba1dbdbc0062e3e6a54dcefe`. Its first numeric data block, after skipping the embedded field-name row, matches all 1,197 cells in local `data/raw/cocomo81.csv` (SHA-256 `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78`) when `project_id` maps to `num`; zero cells mismatch. Do not confuse the second ordinally recoded block with the first numeric-multiplier representation. Project 32 is DATA `1.08`, CPLX `0.85` in both.

DASE's root CC0 declaration covers this file at repository level as distributed, but the cited study's four-dataset CC0 statement does not name COCOMO81. The file header attributes source/transcription/conversion/correction history to multiple upstream contributors. Whether the DASE affirmer had authority to waive all relevant upstream and database rights was not established. Keep COCOMO81 on hold for analysis and publication pending maintainer confirmation or an authoritative upstream rights basis. The matching values do not change its `PROVISIONAL - INDEPENDENTLY CROSS-CHECKED` version status and do not directly verify Boehm's original book page.

Additional published evidence was reviewed on 2026-12-05. Menzies et al. (2007), *Software Effort Estimation and Conclusion Stability*, identifies COC81 as 63 COCOMO-I records sourced from Boehm (1981), pp. 496–497, gives the Unbox file URL, and describes COC81 and NASA93 together as the largest COCOMO-style data source in the public domain. This materially strengthens the public-domain characterization for the exact COC81 source family; Tim Menzies is a co-author and is named as donor in the DASE/PROMISE history. The article is strong published evidence, but it is not a separate rights-holder grant or a formal statement of authority for every upstream contribution and derivative. Record the status as **public-domain characterization supported by strong published evidence; exact rights-holder scope not formally confirmed**. The hold remains until the project's rights decision is resolved.

Zenodo record [268424](https://zenodo.org/records/268424) lists the single file `coc81-dem.arff` (MD5 `646444cc9cf5072f50c946a6869df546`) under CC BY 4.0 and describes 2010 defect/month additions. A 2023 paper separately lists the Unbox `COC81` and Zenodo `Coc81-dem` variants. The exact Zenodo file has not been downloaded and compared in this workspace. Treat its license as evidence for that deposit only; it does not establish rights coverage for the DASE/local COCOMO81 representation.

### Updated operational decisions

- Desharnais: DASE CC0-declared source basis identified; analysis and derived-result publication cleared with the stated upstream-rights caveat. The local CSV is content-equivalent, but its original Derek Jones mirror license itself remains unspecified; record the DASE file as the canonical provenance source for the data table.
- COCOMO81: DASE file identity established and root CC0 declaration recorded; keep rights gate on hold pending upstream authority confirmation.
- Kitchenham: no change; its data reuse gate remains on hold.
- No raw file was overwritten or substituted. No model was fitted and no confirmatory metric was calculated.

### Pinned evidence links

- [DASE repository at commit `37945fbc20797ce85327dec10591051d7c0a1f6f`](https://github.com/danrodrgar/DASE/tree/37945fbc20797ce85327dec10591051d7c0a1f6f)
- [DASE root LICENSE at that commit](https://github.com/danrodrgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/LICENSE)
- [DASE Desharnais ARFF](https://github.com/danrodrgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/datasets/effortEstimation/desharnais_1_1.arff)
- [DASE COCOMO81 ARFF](https://github.com/danrodrgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/datasets/effortEstimation/coc81_1_1.arff)
- [2026 study availability statement](https://arxiv.cnoctave.top/pdf/2611.06948#page=10)
- [CC0 1.0 deed and legal code](https://creativecommons.org/publicdomain/zero/1.0/)
- [Zenodo record 268424 and its listed `coc81-dem.arff` file](https://zenodo.org/records/268424)
