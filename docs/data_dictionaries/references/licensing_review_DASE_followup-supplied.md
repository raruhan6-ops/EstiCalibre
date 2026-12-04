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

Lead: Rodríguez, D. and Dolado, J. (DASE); see [repository](https://github.com/danrodgar/DASE), the cited [study's availability statement](https://arxiv.cnoctave.top/pdf/2611.06948#page=10), and its [reference to commit 37945fb](https://arxiv.cnoctave.top/pdf/2611.06948#page=12). This is a lead for source verification, not a substitute for inspecting the repository snapshot.


## DASE commit 37945fb follow-up — partial verification (4 December 2026)

### Findings that can now be supported

1. **Repository identity corrected.** The study's reference identifies the repository as [`danrodgar/DASE`](https://github.com/danrodgar/DASE), commit `37945fb`, retrieved 17 October 2026. The earlier URL spelling `danrodrgar/DASE` was incorrect and has been corrected here.
2. **The study's CC0 statement is explicit, but its dataset scope is limited by the study's own dataset list.** The study says its four datasets were retrieved from DASE at commit `37945fb` and released under CC0 1.0. Its four datasets are Kitchenham (145), Desharnais (77 complete projects), China (499), and Maxwell (63). **COCOMO81 is not among those four datasets.** Therefore, that study does not provide evidence that a COCOMO81 file was present in, or CC0-licensed by, the cited snapshot.
3. **Current repository metadata is a positive but non-pinned lead.** The live DASE GitHub repository page currently displays a root `LICENSE` and identifies the repository as `CC0-1.0`; it also shows a top-level `datasets` directory. This is evidence about the repository's currently displayed `main` state, not direct proof that the same license file and same scope existed at commit `37945fb`.
4. **The DASE teaching website has a separate notice.** The published DASE course notes page says that the notes are licensed under CC BY-NC-ND 3.0. That notice is presented for the web-published teaching notes; it should not automatically be extended to, or treated as overriding, the data files in the Git repository. The exact boundary between website notes and repository data still needs to be read from the pinned snapshot's notices.
5. **Local snapshots fingerprinted for comparison.** The available local files are:
   - COCOMO81: `COCOMO-81.csv`, 63 rows × 19 columns; SHA-256 `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78`.
   - Desharnais: `Desharnais.csv`, 81 rows × 13 columns; SHA-256 `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64`.

### Verification not completed

The exact Git tree and file blobs for commit `37945fb` could not be retrieved and inspected in this review. Consequently, the following remain unverified:

- Whether the pinned tree contains a COCOMO81 file at all.
- The exact DASE paths, filenames, and formats for Desharnais and any COCOMO81 candidate.
- Whether the pinned commit itself contains a root `LICENSE` with CC0 1.0, and whether its text says that the licence applies to the entire repository or excludes/qualifies third-party datasets.
- Whether any DASE dataset blobs are byte-identical to the local CSVs, or are transformed variants. No byte-level or row-level comparison with DASE blobs has been performed.
- Whether the DASE maintainers had authority to apply CC0 to the third-party source data, including the Desharnais thesis-derived data.

The study's count of 77 Desharnais projects is compatible with a raw 81-row file after excluding four incomplete projects, but this numerical relationship is not proof that the DASE file equals the local 81-row CSV. The file schemas also need to be compared, not inferred from row counts.

### Rights decisions — unchanged

| Dataset | New DASE evidence | Decision |
|---|---|---|
| COCOMO81 | The cited study does not include COCOMO81 in its four-dataset analysis. Current DASE `main` has a CC0-1.0 repository label, but the presence and licensing of a COCOMO81 file in commit `37945fb` are unverified. | **HOLD — exact file and pinned-commit CC0 scope unverified.** Do not model, publish derived results, or redistribute on the strength of this lead. |
| Desharnais | The cited study includes Desharnais and states that its DASE-retrieved dataset is CC0 1.0. The current repository page displays CC0-1.0. The pinned DASE blob and licence scope have not been inspected, and equality with the local 81-row CSV is untested. | **HOLD — promising DASE source, but exact file identity and pinned-commit rights scope unverified.** Do not silently substitute a DASE variant or lift the gate for the Derek Jones CSV. |
| Kitchenham | The study includes Kitchenham in its DASE-retrieved collection, but this does not identify the relationship between the cited DASE file, the separate mirror, and the underlying corporate data rights. | **HOLD — no change.** The original dataset reuse and source-authority review remains separate. |

### Evidence links

- Study availability statement: <https://arxiv.cnoctave.top/pdf/2611.06948#page=10>
- Study bibliography, DASE reference and pinned commit: <https://arxiv.cnoctave.top/pdf/2611.06948#page=12>
- DASE repository (live `main` page; currently displays a CC0-1.0 licence and `datasets` directory): <https://github.com/danrodgar/DASE>
- DASE course notes website (separate CC BY-NC-ND 3.0 notice): <https://danrodgar.github.io/DASE/>
- GitHub explanation that its licence detection is based on repository `LICENSE` files and does not account for dependency or other documentation-based licence complexity: <https://docs.github.com/en/rest/licenses/licenses>
- Published software-effort data-availability statement identifying the DASE `datasets/effortEstimation` directory: <https://www.nature.com/articles/s41598-024-63025-8>

### Next action

Retrieve the complete Git tree for `danrodgar/DASE` at `37945fb` using a GitHub-capable file/commit view; save the commit SHA, tree listing, root `LICENSE`, any dataset-specific notices, and the candidate data blobs. Then compare candidate DASE files to the two local snapshots using SHA-256, row counts, schemas, and normalized row-level comparisons. Only after those checks should the review decide whether a DASE-sourced Desharnais version can be used under CC0. COCOMO81 requires its own positive file-presence and licence-scope evidence; the Desharnais study result cannot be generalized to it.
