# EstiCalibre — Data and Code Distribution Policy

**Prepared:** 2026-12-05
**Repository reviewed:** `raruhan6-ops/EstiCalibre`, public repository
**Reviewed baseline:** `main` at `18813aafa2a5b810ad5041369e8bfcac73b98a8e`
**Purpose:** Separate the distribution of EstiCalibre code from the rights and reuse status of each external dataset.

## 1. Default distribution rule

The repository distributes EstiCalibre source code, configuration, documentation, provenance records, checksums, and non-raw research summaries. It does **not** bundle raw benchmark datasets.

Raw data belong in the researcher's local `data/raw/` directory. That directory is ignored by Git except for a zero-byte `.gitkeep` placeholder. Do not commit raw data, transformed copies that reproduce the source rows, or source archives unless the exact rights holder and applicable terms clearly permit the intended redistribution.

A source URL, public download, checksum match, analysis permission, or permission to publish derived findings is not by itself permission to redistribute the raw file. Keep these questions separate:

1. **Access:** may the researcher obtain the file?
2. **Analysis:** may the file be used for private or academic analysis?
3. **Derived results:** may tables, figures, and summary statistics be published?
4. **Redistribution:** may the raw file or a modified copy be included in this repository or a downloadable package?

This policy adopts the conservative default: no raw dataset redistribution through this repository.

## 2. Dataset-specific status recorded for v0.5

| Dataset | Selected source and recorded rights evidence | Repository distribution decision |
|---|---|---|
| China | Selected local snapshot is byte-identical to DASE `chinaOriginal.arff` at commit `37945fbc20797ce85327dec10591051d7c0a1f6f`. The cited DASE study includes China in its CC0-declared dataset set; Zenodo record [268446](https://zenodo.org/records/268446) also displays CC BY 4.0 for its deposit. | Do not bundle the raw file in this repository. Users must preserve attribution and exact variant identity and comply with the applicable selected-source terms. The recorded rights do not extend to other China variants. |
| NASA93 | Selected file is `nasa93.arff`, not `nasa93-dem.arff`; the local copy matches the exact file in Zenodo record [268419](https://zenodo.org/records/268419), which displays CC BY 4.0. | Do not bundle the raw file in this repository. Users acquiring this exact variant must preserve creator attribution and DOI/source details. |
| Desharnais | The local CSV mirror is pinned to a Derek Jones repository commit whose repository has no root licence. Its 81×12 data table is cell-identical to the DASE `desharnais_1_1.arff` table after dropping the local redundant `id` column. The cited DASE study expressly includes Desharnais in its CC0-declared set. The source review supports analysis and publication of derived results on that DASE source-record basis, with an upstream-rights caveat; it does not independently verify the upstream rights chain or grant rights in the separate mirror repository. | Do not bundle the CSV mirror in this repository. Obtain a copy on a basis that permits the intended use. Prefer the canonical DASE source as documented in the source review; document any conversion to the local CSV schema and preserve row/cell identity. Do not treat the Derek Jones mirror's public URL as a licence. |
| COCOMO81 | Exact 63×19 mirror bytes are pinned and cross-checked, but the mirror has no root licence. The DASE root CC0 declaration and the 2007 paper provide meaningful evidence, but the exact rights-holder authority and scope remain unconfirmed. | Excluded from v0.5 and not redistributed. Do not place the file in `data/raw/` for this project until the rights gate is resolved and a later protocol decision authorizes it. |
| Kitchenham | Pinned public mirror has no root licence; reuse terms for the machine-readable dataset and underlying data are unverified. Kitchenham remains on hold by user direction. | Not redistributed. Do not place the file in `data/raw/` or perform further empirical work unless the reuse gate is resolved and the user authorizes a later study. |
| ISBSG | Access, exact edition/file, and reuse terms have not been established for this project. | Deferred; no data included or redistributed. |

The project-level [source register](source_register.csv) and [dataset rights/reuse review](docs/data_dictionaries/licensing_review.md) contain the exact snapshot hashes, pinned revisions, and supporting notes. The table above summarizes those records; it is not legal advice or an independent chain-of-title investigation.

## 2a. Datasets for Studies 2–4 (added 2026-12-09)

| Dataset | Source and licence | Repository distribution decision |
|---|---|---|
| SiP | [Derek-Jones/SiP_dataset](https://github.com/Derek-Jones/SiP_dataset), pinned commit recorded in `docs/research/study2/gate1_release_access_register.md`. CC BY-NC-ND 4.0. | Not bundled: the NoDerivatives term rules out redistributing modified copies. Only aggregate results are published. |
| CESAW | Carnegie Mellon KiltHub, [doi:10.1184/R1/9922697.v1](https://doi.org/10.1184/R1/9922697.v1). CC BY 4.0. | Not bundled. The licence would permit it with attribution, but the project keeps one rule for all raw data. Only aggregate results are published. |
| JOSSE | Zenodo, [doi:10.5281/zenodo.7022735](https://doi.org/10.5281/zenodo.7022735). CC BY 4.0. Change histories were fetched from the public Apache and Red Hat Jira instances. | Not bundled, and neither are the fetched histories, which contain issue text and personal names. Only aggregate results are published. |

For all three studies, committed tables are aggregates. They contain no per-task or per-issue rows, issue text, or personal names, and group cells with fewer than 30 units are suppressed (decision S4-D8 and its Study 2–3 equivalents). Local paths are set in `configs/study2/sip_v1.yaml`, `configs/study3/cesaw_v1.yaml` and `configs/study4/josse_v1.yaml`, all under the ignored `data/raw/`.

## 3. Local data placemen

The v0.5 configuration expects these approved local file paths:

```tex
data/raw/china.arff
data/raw/nasa93.arff
data/raw/desharnais.csv
```

The files are intentionally absent from Git. Obtain only the exact selected variants and only where the relevant source terms permit your intended activity. Run `esticalibre-readiness` to compare the local snapshot to the source register.

For Desharnais, note that the exact mirror CSV has no independently identified licence in its source repository. The rights review records the content-equivalent DASE source as the basis for analysis and publication of derived results, with an upstream-rights caveat. If converting the DASE ARFF to the expected CSV schema, document the conversion; a transformed CSV may not have the same byte hash as the mirror snapshot even if the data cells match.

COCOMO81, Kitchenham, ISBSG, and other excluded/deferred datasets are not v0.5 inputs. Do not reference them from approved v0.5 configurations or use them in this study. The staging script preserves any pre-existing local COCOMO81/Kitchenham copies while untracking them; they remain ignored by Git. For clarity, move archival copies outside `data/raw/` after confirming your local backup, but do not delete them merely to perform this current-tree cleanup.

## 4. Git history and already-published copies

The reviewed `main` tree tracked five raw files at the review baseline: China, NASA93, Desharnais, COCOMO81, and Kitchenham. Removing those paths from the current tree and adding them to `.gitignore` prevents their inclusion in subsequent commits, but **does not erase the files from earlier commits, public blob URLs, forks, existing clones, cached archives, or previously downloaded packages**.

A complete history cleanup would require a coordinated Git history rewrite (for example, a carefully reviewed `git filter-repo` operation) followed by a force-push. This changes commit hashes and can disrupt collaborators, forks, open pull requests, and references to the published commit `18813aafa2a5b810ad5041369e8bfcac73b98a8e`. Do not perform that operation without repository-owner approval, a backup, collaborator notice, and a plan for old clones. Even after a rewrite, copies already downloaded by others cannot be recalled by Git operations.

If a rights holder or source provider requires removal of a publicly accessible copy, follow the applicable platform and rights-holder process; a normal deletion commit should not be represented as a complete historical takedown.

## 5. EstiCalibre source-code licence

No root `LICENSE` file was present at the reviewed repository revision. The repository is public, but public visibility is not an open-source licence. Until the owner selects and adds a source-code licence, third parties should not assume permission to copy, modify, redistribute, or incorporate the EstiCalibre code.

The project owner must make a separate choice of code licence after confirming ownership and any third-party code obligations. Do not infer a code licence from dataset licences. Conversely, adding a code licence cannot grant rights in any dataset.

## 6. Release checklis

- [ ] Remove the five tracked raw files from the current branch tree while preserving a local working copy outside Git.
- [ ] Ignore all future `data/raw/*` files; retain only `data/raw/.gitkeep`.
- [ ] Update README and implementation-plan status so their data-distribution statements match the actual tree and frozen v0.5 scope.
- [ ] Verify no raw datasets, source archives, credentials, or restricted files are present in the release ZIP or Git-tracked paths.
- [ ] Decide whether a full public Git-history rewrite is necessary; do not imply a normal deletion commit purges prior history.
- [ ] Select and add an EstiCalibre code licence before describing the project as open source or inviting unrestricted code reuse.
- [ ] Rebuild and verify the distributable package after changes; compare its file manifest and hashes with the published release.

**Current disposition:** v0.5 research is complete. This policy addresses repository distribution and maintenance follow-ups; it does not change the frozen research protocol, model results, or dataset scope.
