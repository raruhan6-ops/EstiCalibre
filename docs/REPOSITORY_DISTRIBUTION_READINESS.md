# Repository Distribution Readiness — Review and Remediation

**Reviewed:** 2026-12-05
**Repository:** `raruhan6-ops/EstiCalibre`
**Baseline:** `main` at `18813aafa2a5b810ad5041369e8bfcac73b98a8e`
**Visibility:** Public
**Scope:** Repository distribution only; no change to EstiCalibre v0.5 research conclusions.

## Findings

1. The public repository tracked five raw source datasets under `data/raw/`: China, NASA93, Desharnais, COCOMO81, and Kitchenham.
2. The README said raw datasets were not bundled, which did not match the Git tree.
3. COCOMO81 rights-holder scope and Kitchenham reuse terms are unresolved; both are outside v0.5 analysis scope and should not be redistributed.
4. Desharnais has an upstream-rights caveat. Its content-equivalent DASE source supports analysis and derived-results publication in the rights review, but the separate Derek Jones CSV mirror has no independently identified licence.
5. China and NASA93 have documented rights bases for their exact selected variants, but this repository adopts the simpler conservative policy of not bundling any raw benchmark data.
6. No root `LICENSE` file was present. Public repository visibility is not a code licence.
7. Removing a raw file from a new commit does not remove it from earlier public Git history, forks, clones, caches, or downloaded archives.

## Remediation prepared

- Replace README with accurate local-data instructions, specific rights cautions, and explicit code-licence status.
- Ignore `data/raw/*`, except a zero-byte `.gitkeep` placeholder.
- Remove all five raw source files from the current Git tree using `git rm --cached`, preserving the user's local working copies.
- Add `DATA_DISTRIBUTION.md` with dataset-specific handling and a release checklist.
- Add a superseding current-status note to `implementation_plan.md`, preserving prior phase descriptions as historical planning context.

## Not performed

- No Git history rewrite or force-push.
- No change to repository visibility.
- No choice of EstiCalibre code licence.
- No deletion of local source files.
- No modification of v0.5 protocol or analysis outputs.

The provided PowerShell script is designed for a clean local checkout at the reviewed commit. When started from `main`, it creates and switches to `distribution-readiness/unbundle-raw-data` before staging; it also accepts that exact branch if it already exists at the expected base commit. It stops if the working tree is dirty, the checkout is not at the reviewed commit, or a conflicting review branch already exists. The script was prepared for the owner's local checkout and was not executed by this review environment.

## Required owner decisions after the branch is reviewed

1. Approve or reject the current-tree unbundling of all five raw datasets.
2. Decide whether to rewrite public Git history to purge earlier committed copies. This is a disruptive operation and is not automated here.
3. Select a source-code licence, or deliberately leave the code unlicensed and avoid calling it open source.
