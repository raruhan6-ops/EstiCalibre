# EstiCalibre — DASE commit 37945fb verification report

**Audit date:** 2026-12-04  
**Snapshot supplied:** `DASE-37945fbc20797ce85327dec10591051d7c0a1f6f.zip`  
**Snapshot root:** `DASE-37945fbc20797ce85327dec10591051d7c0a1f6f/`  
**Commit:** `37945fbc20797ce85327dec10591051d7c0a1f6f` (short form `37945fb`)  
**Archive SHA-256:** `2d3716f29f4239ed8e65fa421429e7eafec760d1fc2ed5c058ac23e9749f7336`  
**Archive size:** 46,863,593 bytes  
**Entries:** 601 ZIP entries

## 1. Executive result

The pinned snapshot contains a full Desharnais file and a COCOMO81 file. Both are exact row-content matches to the local CSV snapshots after the documented schema normalizations below.

- **Desharnais:** `datasets/effortEstimation/desharnais_1_1.arff` has 81 projects × 12 attributes. It matches every value in the local `Desharnais.csv` after dropping the local `id` column, which is an exact duplicate of `Project`. This is an exact **row/cell-content** match, not a byte-for-byte match, because the DASE file is ARFF and the local file is CSV with one redundant column.
- **COCOMO81:** `datasets/effortEstimation/coc81_1_1.arff` contains a first numeric data block with 63 projects × 19 fields. It matches the local `COCOMO-81.csv` exactly after mapping `project_id` to `num` and using the first numeric block. It also contains a second, ordinally recoded data block; do not concatenate or confuse that block with the numeric-effort-multiplier block.
- **Desharnais rights:** the DASE root `LICENSE` is CC0 1.0 Universal. In addition, the 2026 study's availability statement explicitly identifies Desharnais among the four datasets retrieved from DASE commit `37945fb` under CC0 1.0. This is sufficient documented basis to treat the **DASE Desharnais file** as CC0-declared for EstiCalibre research analysis, subject to the upstream-rights caveat below.
- **COCOMO81 rights:** the same root-level CC0 notice is present and the file is included in the repository, with no nested `LICENSE`, `COPYING`, or `NOTICE` file in the snapshot. However, the cited 2026 study's four-dataset CC0 statement does **not** include COCOMO81. The COCOMO file itself credits third-party source/transcription/donation/correction history. The repository-level CC0 declaration is evidence, but authority to waive all upstream rights has not been independently established. **Keep the COCOMO81 rights gate on hold pending confirmation from the DASE maintainer or an authoritative upstream rights source.**
- **Kitchenham:** no new rights evidence from this audit; remains on hold.
- No models were fitted and no confirmatory metrics were calculated.

## 2. Snapshot and licence inventory

The supplied archive's internal root directory carries the full commit hash shown above. The archive contains 601 entries and has SHA-256 `2d3716f29f4239ed8e65fa421429e7eafec760d1fc2ed5c058ac23e9749f7336`.

The only licence/copyright-style file found in the snapshot is:

- `LICENSE` at the repository root — SHA-256 `6a1ee543e5282cd9061881edf462e6fdab181f328da71fc2c9a6950a80e94d01`, 6,556 bytes.
- Its text is the full **CC0 1.0 Universal** legal code.
- No nested `LICENSE`, `COPYING`, or `NOTICE` files were found anywhere else in the archive.

The root `README.md` describes the repository as a course/data-analysis project and does not add a dataset-specific carve-out. The two selected dataset files contain their own upstream provenance/attribution comments, but no separate file-level licence. Accordingly, CC0 is declared at repository level. CC0's legal effect still depends on the affirmer having the relevant rights: the CC0 text limits the waiver to rights held by the affirmer and disclaims warranties/third-party clearance. See the [CC0 deed and scope notes](https://creativecommons.org/publicdomain/zero/1.0/).

## 3. Desharnais exact-file verification

### 3.1 Correct DASE file

`datasets/effortEstimation/desharnais_1_1.arff`

The file header identifies it as a PROMISE Software Engineering Repository dataset. It records:

- Donor: Martin Shepperd.
- Corrections: Dan Port, with information from Barbara Kitchenham.
- Original source: J.-M. Desharnais, Université de Montréal, 1989 thesis.
- 81 instances and 12 attributes.
- Four incomplete projects: IDs 38, 44, 66, and 75; its comments say people often use the 77 complete cases.
- `-1` is documented as a missing-value sentinel for the applicable fields.

The other similarly named files are not interchangeable:
- `datasets/effortEstimation/desharnais.csv` is only 35 rows × 2 columns (`effort`, `size`).
- `datasets/effortEstimation/desharnais.arff` is an 81-row, 9-attribute reduced/filtered version.
- `desharnais_1_1.arff` is the full 81-row, 12-attribute version that matches the local file.

### 3.2 Comparison

| Property | DASE ARFF | Local CSV |
|---|---:|---:|
| File | `desharnais_1_1.arff` | `Desharnais.csv` |
| Rows | 81 | 81 |
| Dataset attributes | 12 | 12 plus an extra `id` column |
| Bytes | 7,772 | 3,392 |
| SHA-256 | `6ab4d00a4c3158fbde3372a3f47336e78a8a437e1a9b8558b9074962d0d07430` | `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64` |

Comparison procedure: parse the ARFF `@data` section into its declared 12 attributes; remove the local CSV's `id` column; compare all values in row order. The local `id` column equals `Project` for all 81 rows, so it is redundant.

**Result: exact match across all 81 × 12 = 972 field values; zero mismatched cells.** The file bytes are not identical because the formats and schemas differ.

The four incomplete records remain represented by `-1` sentinel values, not blank CSV cells. Do not describe the local file as having no missingness merely because a generic CSV parser finds no null cells.

### 3.3 Rights decision

The snapshot's root `LICENSE` declares CC0 1.0. Separately, the cited study's availability statement says its public datasets were retrieved from DASE commit `37945fb` and released under CC0 1.0; the paper's four datasets include Desharnais (and do not include COCOMO81). The local CSV's full 12-attribute content matches the DASE `desharnais_1_1.arff` file exactly.

**Decision:** use the DASE `desharnais_1_1.arff` as the canonical provenance source for the same 81-row table. The Desharnais data-reuse gate is **cleared for EstiCalibre analysis and publication of derived results on the basis of the DASE CC0 declaration**, while retaining the caveat that the underlying thesis/PROMISE rights chain was not independently audited. Cite both the DASE commit and the original Desharnais/PROMISE provenance. This is a source-record determination, not a legal opinion.

## 4. COCOMO81 exact-file verification

### 4.1 Correct DASE file

`datasets/effortEstimation/coc81_1_1.arff`

Its header says the data are transcribed from Barry Boehm's *Software Engineering Economics* (1981), pp. 496–497, Table 29-1, as transcribed by Srinivasan and Fisher, then converted to ARFF by Tim Menzies. It identifies Tim Menzies as donor and Dan Port as the 2008 correction contributor. The comments describe the effort multipliers and the COCOMO project data.

The file contains **two `@data` sections**:
1. First data block: numeric effort-multiplier ratios; this is the representation used by the local CSV.
2. Second data block: ordinal category equivalents for the same projects.

The first block includes a leading header-like row (`0,dev_mode,rely,...`) inside the data section. Skip that row, then use the 63 project rows. Do not concatenate both data blocks.

### 4.2 Comparison

| Property | DASE ARFF (first numeric block) | Local CSV |
|---|---:|---:|
| File | `coc81_1_1.arff` | `COCOMO-81.csv` |
| Rows | 63 projects | 63 |
| Columns | 19 | 19 |
| Bytes | 20,467 | 4,938 |
| SHA-256 | `d921cf94be8ba6f376ae34e084adf48fc3c26624ba1dbdbc0062e3e6a54dcefe` | `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78` |

Comparison procedure: parse the first numeric `@data` block; skip its internal field-name row; rename DASE `project_id` to local `num`; compare all 63 rows and all 19 fields in order.

**Result: exact match across all 63 × 19 = 1,197 field values; zero mismatched cells.**

Project 32 is `DATA = 1.08` and `CPLX = 0.85` in both files. This confirms the two repository copies use the same corrected values; it does **not** replace direct inspection of Boehm (1981), pp. 496–497, so the previously assigned status `PROVISIONAL — INDEPENDENTLY CROSS-CHECKED` remains unchanged.

### 4.3 Rights decision — separate from the Desharnais study statement

The root `LICENSE` is CC0 1.0 and the COCOMO file is inside the DASE repository tree. No file-level licence exception was found in this snapshot. That is a repository-level CC0 declaration for the included file as distributed by DASE.

However:
- COCOMO81 is **not** one of the four datasets named in the cited 2026 study's CC0 availability statement.
- The COCOMO file header traces the data to Boehm's 1981 book and to a transcription/conversion/correction chain involving Srinivasan and Fisher, Tim Menzies, and Dan Port.
- The root CC0 text does not prove the DASE affirmer owns all rights in those upstream materials; CC0 itself limits the waiver to rights held by the affirmer and disclaims third-party clearance.

**Decision:** record `CC0 1.0 DECLARED AT DASE REPOSITORY LEVEL; UPSTREAM RIGHTS AUTHORITY UNVERIFIED`. Keep COCOMO81's modelling/publication gate **on hold** until the DASE maintainer confirms the CC0 declaration was intended and authorized to cover `coc81_1_1.arff` including any relevant database rights, or an authoritative upstream rights basis is found. The data-content match does not itself establish rights.

## 5. Updated EstiCalibre decisions

| Dataset | Data identity result | Rights / execution decision |
|---|---|---|
| Desharnais | Exact 81 × 12 match after dropping redundant local `id` | DASE CC0 basis identified; **clear for analysis and derived-result publication**, retain upstream-rights caveat |
| COCOMO81 | Exact 63 × 19 match to first numeric DASE block | Repository-level CC0 declared; **keep hold** pending upstream-rights authority confirmation |
| Kitchenham | Not assessed in this archive audit | **HOLD** |
| China | Not reassessed | Existing Zenodo CC BY 4.0 record evidence unchanged |
| NASA93 | Not reassessed | Existing Zenodo CC BY 4.0 record evidence unchanged |

The DASE copy is a provenance source; do not silently rewrite the local raw CSV files. Preserve the hashes above and record that they are content-equivalent to the selected DASE files after the stated schema mappings.

## 6. References and pinned paths

- DASE repository at the pinned commit: <https://github.com/danrodgar/DASE/tree/37945fbc20797ce85327dec10591051d7c0a1f6f>
- DASE root licence at the pinned commit: <https://github.com/danrodgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/LICENSE>
- DASE Desharnais file: <https://github.com/danrodgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/datasets/effortEstimation/desharnais_1_1.arff>
- DASE COCOMO81 file: <https://github.com/danrodgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/datasets/effortEstimation/coc81_1_1.arff>
- 2026 study availability statement: <https://arxiv.cnoctave.top/pdf/2611.06948#page=10>
- Study reference identifying DASE commit `37945fb`: <https://arxiv.cnoctave.top/pdf/2611.06948#page=12>
- Creative Commons CC0 1.0 deed: <https://creativecommons.org/publicdomain/zero/1.0/>

