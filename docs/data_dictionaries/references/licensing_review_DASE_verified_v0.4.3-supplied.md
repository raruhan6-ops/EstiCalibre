# Dataset Rights and Reuse Review — Updated Source and DASE Audit

**Reviewed:** 2026-12-04  
**Project:** EstiCalibre  
**Status:** Current file identities and public repository licence metadata reviewed. This is a source-record audit, not legal advice or an independent chain-of-title opinion.

## 1. Rights and reuse register

| Dataset / selected file | Rights evidence | Decision | Remaining action |
|---|---|---|---|
| China — local `china.arff`; DASE `chinaOriginal.arff` | The local file is byte-identical to DASE `chinaOriginal.arff` in commit `37945fbc20797ce85327dec10591051d7c0a1f6f`. The cited 2026 study identifies China among the DASE files retrieved from this commit and released under CC0 1.0. Zenodo record 268446 also displays CC BY 4.0. | **ANALYSIS CLEARED** on the selected DASE/CC0 source basis; CC BY 4.0 Zenodo record is additional evidence. Preserve attribution and exact variant. | Preserve the source snapshot and licence metadata; do not extend the decision to other China variants. |
| NASA93 — `nasa93.arff` | DASE commit file is 19,746 bytes, SHA-256 `bcc97ecc9ab3f0f05da692075288d682478866bf8a7bb2b779b6b8de617d41d5`, and MD5 `6bfcb7491cb8c592a7e719a50e086167`. The MD5 exactly matches the `nasa93.arff` file listed on Zenodo record 268419, whose Rights metadata lists CC BY 4.0. | **ANALYSIS CLEARED** for the exact `nasa93.arff` variant under the recorded CC BY 4.0 deposit terms, subject to attribution. | Preserve the record export, DOI, MD5/SHA-256, and do not substitute `nasa93-dem.arff`. |
| Desharnais — DASE `desharnais_1_1.arff` | DASE root `LICENSE` is CC0 1.0; the cited 2026 study explicitly includes Desharnais in its four-dataset CC0 statement. Exact 81 × 12 row-content match to local CSV after dropping the duplicate local `id`. | **ANALYSIS AND DERIVED-RESULTS USE CLEARED** for the exact DASE source, with upstream-rights caveat. | Use DASE file as canonical source; preserve PROMISE donor/correction/original thesis attribution and caveat. |
| COCOMO81 — DASE `coc81_1_1.arff` first numeric block / local `COCOMO-81.csv` | DASE root CC0 exists, but the cited 2026 study's four-dataset CC0 list does not include COCOMO81. Header provenance names Boehm (1981), Srinivasan and Fisher, Tim Menzies, and Dan Port. Zenodo record 268424 lists Tim Menzies as creator and CC BY 4.0 for its single file `coc81-dem.arff` (MD5 `646444cc9cf5072f50c946a6869df546`); this is a distinct variant not yet compared to DASE/local data. Zenodo policy states that depositors must possess appropriate rights, but it does not independently validate upstream title. CC0 itself only applies to rights the affirmer owns. | **HOLD — DO NOT MODEL OR PUBLISH DERIVED COCOMO81 RESULTS YET.** | Obtain `coc81-dem.arff` and compare 63 project rows/core fields; request written confirmation from Tim Menzies and/or DASE maintainer that the stated CC BY/CC0 terms cover the same core COCOMO81 material and its upstream/database rights. Alternatively document another authoritative licence/permission for this exact content. |
| Kitchenham — separate ARFF / corporate data | Article CC BY-NC-ND licence covers the article, not automatically the machine-readable dataset or original CSC records. | **HOLD** | Establish a licence or written permission for the dataset itself before calculating any paired metrics. |
| ISBSG | Not received and not part of the current core scope. | **DEFERRED** | Separate access and rights audit would be required before adding it. |

## 2. Exact source snapshot facts

- DASE repository: [danrodgar/DASE](https://github.com/danrodgar/DASE)
- Pinned commit: [`37945fbc20797ce85327dec10591051d7c0a1f6f`](https://github.com/danrodgar/DASE/tree/37945fbc20797ce85327dec10591051d7c0a1f6f)
- Supplied archive SHA-256: `2d3716f29f4239ed8e65fa421429e7eafec760d1fc2ed5c058ac23e9749f7336`
- Only licence/copyright-style file found in the archive: repository root `LICENSE`; no nested `LICENSE`, `COPYING`, or `NOTICE` files were found.
- DASE `index.qmd` separately says the teaching notes are CC BY-NC-ND 3.0. This is recorded as a scope ambiguity for the notes/site, not silently reinterpreted as a licence for data files.

## 3. COCOMO81 — additional rights lead and why the hold remains

Zenodo record [10.5281/zenodo.268424](https://zenodo.org/records/268424) is titled `coc8`, identifies Tim Menzies as creator, displays CC BY 4.0, and lists one file: `coc81-dem.arff` (5.2 kB; MD5 `646444cc9cf5072f50c946a6869df546`). Its description lists `coc81-dem`, `coc81`, `coc81lnh`, and `cocomo2000` variants. Its change log says JPL experts added expected defects and months in March 2010 to create `coc81-dem`; it also records a December 2009 correction for project-32 DATA/CPLX and the February 2006 donation by Tim Menzies.

Zenodo developer documentation says a deposit's selected licence applies to all files in that deposit. Zenodo policy says depositors must possess the appropriate rights and remain owners; the repository does not acquire ownership. This makes record 268424 a real CC BY 4.0 rights declaration for the listed `coc81-dem.arff` file. It does not, without the actual file and a source comparison, prove that it is byte/row equivalent to the DASE `coc81_1_1.arff` core table or that Tim Menzies/DASE has authority over all upstream Boehm/Srinivasan-Fisher material.

The cited 2026 DASE CC0 study names Kitchenham, Desharnais, China, and Maxwell, not COCOMO81. The root DASE CC0 notice therefore remains a repository-level declaration for COCOMO81 without the same corroborating dataset-specific statement. CC0's legal code says its affirmer applies the waiver only to rights of which the affirmer is owner and disclaims responsibility for clearing third-party rights. **Keep COCOMO81 on hold.**

A 2023 COCOMO paper points to a public Unbox.org COC81 CSV and describes the datasets as openly available, and older scholarly work has described COC81 as public domain. These are useful historical reuse/provenance leads, but they are not a dataset licence or a written rights-holder permission for the selected DASE/local file. Do not use those descriptions alone to lift the hold.

### Suggested rights clarification request

Request that Tim Menzies and/or DASE maintainers confirm in writing:
1. Whether the CC BY 4.0 statement on Zenodo record 268424 is intended to license the COCOMO81 base project table as well as the `coc81-dem` additions.
2. Whether DASE `coc81_1_1.arff` and the first numeric 63 × 19 block in the local `COCOMO-81.csv` are covered by that CC BY 4.0 grant or the DASE root CC0 declaration.
3. Whether the licensor has authority to grant the relevant copyright/database rights for the Boehm / Srinivasan-Fisher source data, or whether any upstream exclusions/attribution terms apply.
4. The preferred citation and whether academic analysis and publication of derived results are permitted.

## 4. Desharnais data handling (rights and provenance interface)

The DASE `desharnais_1_1.arff` is the canonical analysis source. It contains 81 rows × 12 fields and is CC0-declared in the DASE snapshot; the cited 2026 study names Desharnais in its CC0 data statement. The local `Desharnais.csv` matches after dropping the redundant `id` field. Five `-1` sentinel values represent missing `TeamExp` / `ManagerExp` data in four projects; raw n=81, complete-case n=77. These values are not recoded in the raw file. See `EstiCalibre_Desharnais_Data_Reconciliation_v1.0.md`.

Bibliographic metadata caveat: the DASE ARFF cites the original Desharnais thesis as 1989, while an earlier Derek Jones source description used in this audit cites 1988. Verify the primary thesis catalogue/title page before final reference formatting.

## 5. Important licence/source references

- DASE pinned source: https://github.com/danrodgar/DASE/tree/37945fbc20797ce85327dec10591051d7c0a1f6f
- Cited 2026 DASE study and availability statement: https://arxiv.cnoctave.top/pdf/2611.06948#page=10
- Zenodo COCOMO81 deposit 268424: https://zenodo.org/records/268424
- Zenodo NASA93 deposit 268419: https://zenodo.org/records/268419
- Zenodo China deposit 268446: https://zenodo.org/records/268446
- Zenodo licensing policy: https://about.zenodo.org/policies/
- Zenodo licence application across files in one record: https://developers.zenodo.org/
- Zenodo record permission FAQ: https://support.zenodo.org/help/en-gb/2-content/21-can-i-get-permission-to-use-a-specific-record
- CC0 1.0 legal code: https://creativecommons.org/publicdomain/zero/1.0/legalcode.en
- CC BY 4.0 legal code: https://creativecommons.org/licenses/by/4.0/legalcode.en
- CoBRA et al. (2023) data-availability statement: https://doi.org/10.1002/smr.2569

**Execution status:** No models fitted; no confirmatory metrics computed. COCOMO81 and Kitchenham remain blocked; ISBSG deferred.
