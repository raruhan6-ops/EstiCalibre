# Dataset Rights and Reuse Review — DASE Snapshot Verification

**Reviewed:** 2026-12-04  
**Project:** EstiCalibre  
**Status:** Updated after inspection of the supplied DASE snapshot at commit `37945fb`.

This is a source-record and file-identity audit, not a legal opinion or independent verification of every upstream rights holder's chain of title. The exact archive, file hashes, table comparisons, and licence evidence are recorded below. Do not treat a repository licence as proof that its maintainer owns third-party rights not held by them.

## 1. Updated rights register

| Dataset and selected source | Rights evidence | Current decision | Remaining action |
|---|---|---|---|
| China — Zenodo record [268446](https://zenodo.org/records/268446), DOI `10.5281/zenodo.268446` | Rights field lists CC BY 4.0 for the Zenodo deposit. | **CC BY 4.0 identified** for that deposit; follow attribution and licence terms. | Preserve a dated Rights metadata copy/export. |
| NASA93 — Zenodo record [268419](https://zenodo.org/records/268419), DOI `10.5281/zenodo.268419` | Rights field lists CC BY 4.0 for the Zenodo deposit; it includes `nasa93.arff` and `nasa93-dem.arff`. | **CC BY 4.0 identified** for that deposit; use the specific `nasa93.arff` version with attribution. | Preserve a dated Rights metadata copy/export. |
| Desharnais — DASE commit `37945fbc20797ce85327dec10591051d7c0a1f6f`, file `datasets/effortEstimation/desharnais_1_1.arff` | The pinned snapshot has a root `LICENSE` containing CC0 1.0 Universal and no nested `LICENSE`, `COPYING`, or `NOTICE`. The 2026 study's availability statement explicitly says its four DASE-retrieved datasets are CC0 1.0; Desharnais is one of those four. The exact 81 × 12 data table matches the local CSV after dropping the local `id` column, which duplicates `Project`. | **CC0 declared — clear for EstiCalibre analysis and publication of derived results from this DASE-sourced file**, with upstream-rights caveat retained. | Cite DASE commit and preserve the PROMISE donor/correction and original-thesis provenance. Do not silently claim independent title-chain verification. |
| COCOMO81 — DASE commit `37945fbc20797ce85327dec10591051d7c0a1f6f`, file `datasets/effortEstimation/coc81_1_1.arff` | Same root-level CC0 1.0 `LICENSE`; no nested file-specific licence/notice. The DASE file is an exact 63 × 19 row-content match to the local CSV using the first numeric `@data` block. However, the cited 2026 study's four-dataset CC0 availability statement does **not** name COCOMO81. The file itself attributes the data to Boehm (1981), transcribed by Srinivasan and Fisher, converted/donated by Tim Menzies, and corrected by Dan Port. | **CC0 declared at repository level, but upstream rights authority is not independently verified. KEEP HOLD** for exploratory/confirmatory modelling and derived-result publication until the DASE maintainer or an authoritative upstream source confirms that the CC0 dedication is authorized to cover this file and relevant upstream/database rights. | Request written confirmation from the DASE maintainer or establish an authoritative upstream rights basis. Do not infer the separate Zenodo `coc81-dem.arff` CC BY 4.0 record covers this file. |
| Kitchenham — separate CSC project dataset / mirror | The 2002 article's CC BY-NC-ND notice applies to the article, not automatically to its separate machine-readable dataset or underlying CSC records. | **HOLD — dataset reuse terms unverified.** | Locate an explicit dataset licence or written permission; keep empirical calculations blocked. |

## 2. DASE pinned snapshot inspected

**Repository:** [danrodgar/DASE](https://github.com/danrodgar/DASE)  
**Pinned commit:** [`37945fbc20797ce85327dec10591051d7c0a1f6f`](https://github.com/danrodgar/DASE/tree/37945fbc20797ce85327dec10591051d7c0a1f6f)  
**Supplied archive:** `DASE-37945fbc20797ce85327dec10591051d7c0a1f6f.zip`  
**Archive SHA-256:** `2d3716f29f4239ed8e65fa421429e7eafec760d1fc2ed5c058ac23e9749f7336`  
**Archive size:** 46,863,593 bytes; 601 ZIP entries.

The archive's internal top-level directory includes the full commit hash. Its only licence/copyright-style file is the repository-root `LICENSE`, SHA-256 `6a1ee543e5282cd9061881edf462e6fdab181f328da71fc2c9a6950a80e94d01`. The file is the full CC0 1.0 Universal legal code. No nested `LICENSE`, `COPYING`, or `NOTICE` file was present.

The `README.md` does not provide a dataset-specific licence schedule or a list of exclusions. The two dataset files contain upstream provenance comments, not separate licence terms.

### What the CC0 evidence means

The repository snapshot makes a repository-level CC0 1.0 declaration. The 2026 study independently states that its public files were retrieved from this DASE commit and released under CC0 1.0. Its four datasets are Kitchenham, Desharnais, China, and Maxwell; **COCOMO81 is not among them**.

CC0 is intended to waive the affirmer's copyright and related/database rights to the extent permitted. The CC0 legal code and deed do not guarantee that the affirmer owns third-party rights or can clear other persons' rights. Therefore:
- Desharnais has two mutually reinforcing pieces of evidence: the repository-root CC0 notice and the study's explicit CC0 statement for a set that includes Desharnais.
- COCOMO81 has the repository-root CC0 declaration, but no additional statement from the cited study. The file's source chain identifies third-party contributors/sources, so authority to waive all relevant upstream rights remains unresolved.

This review does not treat the CC0 notice as a guarantee or legal opinion.

## 3. Desharnais file identity and rights

### Correct DASE file

`datasets/effortEstimation/desharnais_1_1.arff`

The file header identifies a PROMISE Software Engineering Repository dataset and records:
- Donor: Martin Shepperd.
- Corrections by Dan Port, with information from Barbara Kitchenham.
- Original source: J.-M. Desharnais, Université de Montréal, master's thesis, 1989.
- 81 instances and 12 attributes.
- Four incomplete projects: 38, 44, 66, and 75; many studies use the 77 complete cases.
- `-1` as the missing-value sentinel for fields with missing data.

The archive has other similarly named files, but they are not the exact full-schema match:
- `desharnais.csv`: 35 rows × 2 columns (`effort`, `size`).
- `desharnais.arff`: 81 rows × 9 attributes (reordered/reduced representation).
- `desharnais_1_1.arff`: 81 rows × 12 attributes and matches the local full table.

### Exact comparison with local `Desharnais.csv`

| Property | DASE file | Local file |
|---|---:|---:|
| File | `desharnais_1_1.arff` | `Desharnais.csv` |
| Dimensions | 81 × 12 | 81 × 13 |
| Bytes | 7,772 | 3,392 |
| SHA-256 | `6ab4d00a4c3158fbde3372a3f47336e78a8a437e1a9b8558b9074962d0d07430` | `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64` |

The local `id` column is identical to `Project` across all 81 rows. After removing only that redundant column and parsing the DASE `@data` values, all 81 rows and all 12 attributes match in the same order: **972/972 cells match; zero mismatches**. Hashes differ because one file is ARFF and the other CSV, with the local file carrying the redundant column.

The 81-row count is now source-identified for the selected DASE/PROMISE variant. The older Derek Jones README describes 80 rows; the selected DASE/PROMISE ARFF has 81, with four incomplete projects and 77 complete cases. Preserve this source-version discrepancy in the protocol rather than silently overwriting it. The DASE header says 1989 for the original thesis; an older repository note uses 1988, so cite the year as stated in the actual source consulted and preserve the discrepancy in references if needed.

**Rights decision:** For EstiCalibre's use of the exact DASE source file, the root CC0 declaration plus the study's explicit CC0 statement that includes Desharnais gives a sufficiently documented basis to clear the data-reuse gate for analysis and publication of derived results. Keep the upstream title-chain caveat, preserve upstream attribution, and do not make a legal guarantee.

## 4. COCOMO81 file identity and rights

### Correct DASE file

`datasets/effortEstimation/coc81_1_1.arff`

Its header states that the dataset is transcribed from Boehm's *Software Engineering Economics* (1981), pp. 496–497, Table 29-1, as transcribed by Srinivasan and Fisher, then converted to ARFF by Tim Menzies. It lists Tim Menzies as donor and Dan Port as a correction contributor. It also describes corrections and the effort-multiplier fields.

This ARFF contains **two `@data` sections**:
1. First block: numeric multiplier ratios; use this block for comparison with the local CSV.
2. Second block: ordinal equivalents, included as an alternative representation.

The first block begins with an embedded header-like row (`0,dev_mode,rely,...`) inside `@data`. Skip this row and then read the 63 project rows. Do not combine the two blocks.

### Exact comparison with local `COCOMO-81.csv`

| Property | DASE file, first numeric block | Local file |
|---|---:|---:|
| File | `coc81_1_1.arff` | `COCOMO-81.csv` |
| Dimensions | 63 × 19 | 63 × 19 |
| Bytes | 20,467 | 4,938 |
| SHA-256 | `d921cf94be8ba6f376ae34e084adf48fc3c26624ba1dbdbc0062e3e6a54dcefe` | `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78` |

Mapping DASE `project_id` to local `num` yields **1,197/1,197 matching cells; zero mismatches**. The local CSV corresponds to the first numeric block, not the second ordinally recoded block.

Project 32 has `DATA = 1.08` and `CPLX = 0.85` in both files. This cross-check confirms that these two repository copies encode the same values; it is not a new primary-source check of Boehm's original page. Keep the previous status `PROVISIONAL — INDEPENDENTLY CROSS-CHECKED` until the original source page or an authenticated facsimile is inspected.

### Rights decision

The repository-level CC0 notice is present for this file and there is no nested licence exception in the snapshot. But the cited study's CC0 statement covers only its four selected datasets and does not mention COCOMO81. The file's own attribution comments identify multiple upstream contributors/sources. Therefore the repository-level CC0 declaration is evidence, but the authority of the DASE affirmer over all relevant upstream rights remains uncertain.

**Decision: keep COCOMO81 on hold.** Ask the DASE maintainer to confirm that the root CC0 dedication was intended and authorized to cover `coc81_1_1.arff`, including applicable database rights, or identify an authoritative upstream licence/permission. Do not assume the CC BY 4.0 licence on the separate Zenodo `coc81-dem.arff` deposit automatically covers this `coc81_1_1.arff` or the expanded CSV mirror.

## 5. Operational effect

- Desharnais: rights gate cleared for analysis and publication of derived results when using the DASE source, subject to the upstream-rights caveat.
- COCOMO81: file identity confirmed; rights gate stays on hold pending upstream-rights authority confirmation.
- COCOMO81 project-32 values: still provisional / independently cross-checked, not primary-source verified.
- Kitchenham: unchanged hold.
- China and NASA93: their selected Zenodo CC BY 4.0 record evidence remains unchanged.
- No local raw dataset was overwritten or redistributed. No model was fitted and no confirmatory metric was calculated.

## 6. Evidence and source links

- DASE repository at pinned commit: <https://github.com/danrodgar/DASE/tree/37945fbc20797ce85327dec10591051d7c0a1f6f>
- DASE root `LICENSE`: <https://github.com/danrodgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/LICENSE>
- DASE Desharnais file: <https://github.com/danrodgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/datasets/effortEstimation/desharnais_1_1.arff>
- DASE COCOMO81 file: <https://github.com/danrodgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/datasets/effortEstimation/coc81_1_1.arff>
- 2026 study availability statement: <https://arxiv.cnoctave.top/pdf/2611.06948#page=10>
- 2026 study reference identifying the DASE commit: <https://arxiv.cnoctave.top/pdf/2611.06948#page=12>
- Creative Commons CC0 1.0 deed: <https://creativecommons.org/publicdomain/zero/1.0/>
- China Zenodo record 268446: <https://zenodo.org/records/268446>
- NASA93 Zenodo record 268419: <https://zenodo.org/records/268419>
- COCOMO81 Zenodo record 268424: <https://zenodo.org/records/268424>
