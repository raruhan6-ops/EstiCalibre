# Dataset Rights and Reuse Review

**Reviewed:** 2026-12-04  
**Scope:** Four core candidate datasets. Kitchenham remains separately on hold as documented in `analysis_protocol.md` and `kitchenham.md`.

This is a source-record review, not a legal opinion or independent verification of each uploader's chain of title. Record-level license metadata is documented per exact source; a public URL alone is not treated as a license. Do not redistribute a file unless the identified terms permit it.

| Dataset and local snapshot | Rights evidence | Current decision | Remaining action |
|---|---|---|---|
| China — `data/raw/china.arff`, Zenodo record [268446](https://zenodo.org/records/268446), DOI `10.5281/zenodo.268446` | The record's Rights section lists Creative Commons Attribution 4.0 International (CC BY 4.0). The local file hash is recorded in `source_register.csv`. | License identified for the Zenodo deposit; reuse and redistribution are subject to CC BY 4.0 attribution and terms. Cite the record and creator. | Preserve a dated copy/export of the Rights metadata with the research archive. This confirms the record metadata, not independent title-chain verification. |
| NASA93 — `data/raw/nasa93.arff`, Zenodo record [268419](https://zenodo.org/records/268419), DOI `10.5281/zenodo.268419` | The record's Rights section lists Creative Commons Attribution 4.0 International (CC BY 4.0). The record identifies creator Tim Menzies and contains both `nasa93.arff` and `nasa93-dem.arff`; the selected local file is `nasa93.arff`. | License identified for this Zenodo deposit; reuse and redistribution are subject to CC BY 4.0 attribution and terms. Cite the record and creator. | Preserve a dated copy/export of the Rights metadata with the research archive. This confirms the record metadata, not independent title-chain verification. |
| COCOMO81 — `data/raw/cocomo81.csv`, pinned Derek Jones mirror commit `e3fbd4faa2a5aec94b06535369664c3ebbcbac39` | The mirror repository has no root `LICENSE` file. The Zenodo record [268424](https://zenodo.org/records/268424) describes COCOMO81 variants and a correction history, but its Rights section does not display a license. Neither repository visibility nor the citation to Boehm's book supplies a dataset license. | **Unresolved.** Keep model use, publication of derived results, and redistribution gated pending an authoritative reuse basis. | Find an explicit license or written permission for the exact mirror/source data. Continue the separate project-32 correction/version audit. |
| Desharnais — `data/raw/desharnais.csv`, pinned Derek Jones mirror commit `e3fbd4faa2a5aec94b06535369664c3ebbcbac39` | The mirror repository has no root `LICENSE` file. Its [README](https://github.com/Derek-Jones/Software-estimation-datasets/blob/e3fbd4faa2a5aec94b06535369664c3ebbcbac39/README.MD) cites the 1988 thesis and describes 80 rows, while the pinned CSV has 81 projects. No dataset-specific rights statement for the CSV or underlying thesis data was found in the reviewed records. | **Unresolved.** Keep model use, publication of derived results, and redistribution gated pending an authoritative reuse basis. | Find an explicit license or written permission covering the exact CSV/source data. Preserve the 80-versus-81 discrepancy in the protocol and verify the 81-row file against an authoritative source before freeze. |

## Operational effect

- China and NASA93 have explicit CC BY 4.0 metadata on their selected Zenodo records. Preserve attribution and the source/license links in any outputs. This does not approve strict ex-ante features; measurement timing remains unresolved.
- COCOMO81 and Desharnais remain excluded from confirmatory calculations until dataset reuse terms are identified. Public access to the mirror is not sufficient evidence of permission.
- No dataset has been redistributed by this review. No model has been fitted and no test was run.

## Evidence checked

- China Zenodo record 268446, Rights section: CC BY 4.0 — <https://zenodo.org/records/268446>
- NASA93 Zenodo record 268419, Rights section: CC BY 4.0 — <https://zenodo.org/records/268419>
- COCOMO81 Zenodo record 268424, record description and Rights section — <https://zenodo.org/records/268424>
- Derek Jones collection repository and file inventory — <https://github.com/Derek-Jones/Software-estimation-datasets>
- Zenodo's guidance says reuse permission depends on the license shown in the record's Rights section and that Zenodo does not own user-uploaded content — <https://support.zenodo.org/help/en-gb/2-content/21-can-i-get-permission-to-use-a-specific-record>

## New source lead to verify (not yet a rights clearance)

A 2026 software-effort study states that its public files were retrieved from the DASE repository at commit `37945fb` and that the datasets are released under CC0 1.0; its references identify DASE as the Rodríguez and Dolado repository. This may provide a better licensed source route for one or more core datasets. The exact DASE commit contents, per-file scope of the CC0 notice, and byte-level equivalence to the selected COCOMO81 and Desharnais files have not yet been independently inspected. Therefore the existing rights decisions and `source_register.csv` license values remain unchanged. Do not infer that the DASE notice licenses the separate Derek Jones mirror unless the exact files and license scope are verified.

Next check: inspect the cited DASE commit and its license/attribution notices, identify the exact COCOMO81 and Desharnais files there, compare their bytes and row contents with the local snapshots, and update provenance to the DASE source only if that comparison and rights scope support it. If files differ, record the differences and do not silently substitute them.

Lead: Rodríguez, D. and Dolado, J. (DASE); see [repository](https://github.com/danrodrgar/DASE), the cited [study's availability statement](https://arxiv.cnoctave.top/pdf/2611.06948#page=10), and its [reference to commit 37945fb](https://arxiv.cnoctave.top/pdf/2611.06948#page=12). This is a lead for source verification, not a substitute for inspecting the repository snapshot.
