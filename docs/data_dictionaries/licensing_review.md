# Dataset Rights and Reuse Review

**Reviewed:** 2026-12-04  
**Scope:** Four core candidate datasets. Kitchenham remains separately on hold as documented in `analysis_protocol.md` and `kitchenham.md`.

This is a source-record review, not a legal opinion or independent verification of each uploader's chain of title. Record-level license metadata is documented per exact source; a public URL alone is not treated as a license. Do not redistribute a file unless the identified terms permit it.

| Dataset and local snapshot | Rights evidence | Current decision | Remaining action |
|---|---|---|---|
| China — `data/raw/china.arff`, Zenodo record [268446](https://zenodo.org/records/268446), DOI `10.5281/zenodo.268446` | The record's Rights section lists Creative Commons Attribution 4.0 International (CC BY 4.0). The local file hash is recorded in `source_register.csv`. | License identified for the Zenodo deposit; reuse and redistribution are subject to CC BY 4.0 attribution and terms. Cite the record and creator. | Preserve a dated copy/export of the Rights metadata with the research archive. This confirms the record metadata, not independent title-chain verification. |
| NASA93 — `data/raw/nasa93.arff`, Zenodo record [268419](https://zenodo.org/records/268419), DOI `10.5281/zenodo.268419` | The record's Rights section lists Creative Commons Attribution 4.0 International (CC BY 4.0). The record identifies creator Tim Menzies and contains both `nasa93.arff` and `nasa93-dem.arff`; the selected local file is `nasa93.arff`. | License identified for this Zenodo deposit; reuse and redistribution are subject to CC BY 4.0 attribution and terms. Cite the record and creator. | Preserve a dated copy/export of the Rights metadata with the research archive. This confirms the record metadata, not independent title-chain verification. |
| COCOMO81 — `data/raw/cocomo81.csv`, pinned Derek Jones mirror commit `e3fbd4faa2a5aec94b06535369664c3ebbcbac39` | The mirror has no root `LICENSE`. A supplied and independently checked DASE snapshot has a root CC0 1.0 `LICENSE` and contains a COCOMO81 ARFF whose first numeric block matches all 63x19 local CSV cells. However, COCOMO81 is absent from the cited study's four-dataset CC0 statement, and the file credits upstream sources/contributors whose rights authority was not established. | **HOLD.** Record the DASE repository-level declaration, but do not clear analysis/publication until its authority over the upstream data is confirmed. | Obtain maintainer confirmation or an authoritative upstream rights basis. The content match is not itself rights clearance. |
| Desharnais — `data/raw/desharnais.csv`, pinned Derek Jones mirror commit `e3fbd4faa2a5aec94b06535369664c3ebbcbac39` | DASE commit `37945fbc20797ce85327dec10591051d7c0a1f6f` has a root CC0 1.0 `LICENSE`; the cited study explicitly includes its Desharnais data in the CC0 statement. Its full 81x12 ARFF matches every data cell in the local 81x13 CSV after dropping `id`, which equals `Project` for all rows. The supplied archive and individual file hashes were checked against the verification report. | **Cleared for analysis and publication of derived results on this DASE source-record basis; upstream-rights caveat remains.** | Cite the DASE commit and PROMISE provenance. Preserve the 80-versus-81 README discrepancy and sentinel handling. This is not independent title-chain verification. |

## Operational effect

- China and NASA93 have explicit CC BY 4.0 metadata on their selected Zenodo records. Preserve attribution and the source/license links in any outputs. This does not approve strict ex-ante features; measurement timing remains unresolved.
- COCOMO81 remains excluded from analysis/publication pending upstream-rights authority for the DASE CC0 declaration. Desharnais analysis and derived-result publication are cleared through the content-identical DASE CC0 source, with the upstream-rights caveat; the local CSV's original mirror license remains unspecified.
- No dataset has been redistributed by this review. No model has been fitted and no test was run.

## Evidence checked

- China Zenodo record 268446, Rights section: CC BY 4.0 — <https://zenodo.org/records/268446>
- NASA93 Zenodo record 268419, Rights section: CC BY 4.0 — <https://zenodo.org/records/268419>
- COCOMO81 Zenodo record 268424, record description and Rights section — <https://zenodo.org/records/268424>
- Derek Jones collection repository and file inventory — <https://github.com/Derek-Jones/Software-estimation-datasets>
- Zenodo's guidance says reuse permission depends on the license shown in the record's Rights section and that Zenodo does not own user-uploaded content — <https://support.zenodo.org/help/en-gb/2-content/21-can-i-get-permission-to-use-a-specific-record>

## DASE snapshot verification (2026-12-04)

The supplied archive `DASE-37945fbc20797ce85327dec10591051d7c0a1f6f.zip` was available in Downloads and inspected directly. Its SHA-256 is `2d3716f29f4239ed8e65fa421429e7eafec760d1fc2ed5c058ac23e9749f7336` (46,863,593 bytes; 601 entries). Its root `LICENSE` is the CC0 1.0 Universal legal code (SHA-256 `6a1ee543e5282cd9061881edf462e6fdab181f328da71fc2c9a6950a80e94d01`); no nested `LICENSE`, `COPYING`, or `NOTICE` entries were present.

### Desharnais

The pinned file `datasets/effortEstimation/desharnais_1_1.arff` has SHA-256 `6ab4d00a4c3158fbde3372a3f47336e78a8a437e1a9b8558b9074962d0d07430` and 81 rows x 12 attributes. I parsed its ARFF data and compared it with local `data/raw/desharnais.csv` (SHA-256 `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64`), excluding only the local `id` column. `id` equals `Project` in all 81 local rows. All 972 remaining cells match; there are zero mismatches.

The DASE file header describes the PROMISE data, donor Martin Shepperd, corrections by Dan Port with information from Barbara Kitchenham, original source as the 1989 Desharnais thesis, four incomplete projects, and `-1` missing-value sentinels. The cited study explicitly includes Desharnais among four DASE-retrieved datasets declared CC0. On this source-record basis, the equivalent Desharnais data are cleared for EstiCalibre analysis and publication of derived results. Retain the caveat that the upstream title/rights chain was not independently audited. The Derek Jones README's 80-row note remains a documented discrepancy; the verified full source has 81 rows, four incomplete (77 complete cases).

### COCOMO81

The pinned file `datasets/effortEstimation/coc81_1_1.arff` has SHA-256 `d921cf94be8ba6f376ae34e084adf48fc3c26624ba1dbdbc0062e3e6a54dcefe`. Its first numeric data block, after skipping the embedded field-name row, matches all 1,197 cells in local `data/raw/cocomo81.csv` (SHA-256 `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78`) when `project_id` maps to `num`; zero cells mismatch. Do not confuse the second ordinally recoded block with the first numeric-multiplier representation. Project 32 is DATA `1.08`, CPLX `0.85` in both.

DASE's root CC0 declaration covers this file at repository level as distributed, but the cited study's four-dataset CC0 statement does not name COCOMO81. The file header attributes source/transcription/conversion/correction history to multiple upstream contributors. Whether the DASE affirmer had authority to waive all relevant upstream and database rights was not established. Keep COCOMO81 on hold for analysis and publication pending maintainer confirmation or an authoritative upstream rights basis. The matching values do not change its `PROVISIONAL - INDEPENDENTLY CROSS-CHECKED` version status and do not directly verify Boehm's original book page.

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
