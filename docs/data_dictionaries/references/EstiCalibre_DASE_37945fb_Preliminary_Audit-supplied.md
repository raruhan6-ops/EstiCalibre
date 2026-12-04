# EstiCalibre — DASE commit 37945fb preliminary audit

**Audit date:** 4 December 2026  
**Outcome:** Lead strengthened; rights gates remain in place.

## Decision summary

- The study explicitly identifies `danrodgar/DASE`, commit `37945fb`, and states that its four retrieved datasets are CC0 1.0.
- The four datasets listed are Kitchenham (145), Desharnais (77 complete), China (499), and Maxwell (63). COCOMO81 is not listed.
- The live DASE repository page currently shows a top-level `LICENSE` labelled CC0-1.0 and a `datasets` directory. This is current-`main` metadata, not inspection of the pinned commit.
- The DASE teaching-notes website separately states CC BY-NC-ND 3.0 for the course notes. Do not conflate that web-notes notice with the repository dataset files.
- Exact commit-tree inspection, file identity checks, and CC0 scope verification were not completed; no DASE blobs were available for hashing or row comparison.

## Local comparison targets

| Local file | Rows × columns | SHA-256 |
|---|---:|---|
| `COCOMO-81.csv` | 63 × 19 | `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78` |
| `Desharnais.csv` | 81 × 13 | `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64` |

The study's 77 complete Desharnais records are consistent with—but do not prove identity to—a raw 81-row dataset after four incomplete rows are excluded. Schemas, values, and file hashes still need direct comparison.

## Dataset decisions

| Dataset | Decision | Reason
|---|---|
| COCOMO81 | **HOLD** | Not in the four datasets named by the study; presence and licence at the pinned DASE commit unverified.
| Desharnais | **HOLD** | DASE source and CC0 claim are promising, but exact pinned blob and licence scope are unverified; local CSV equality is untested.
| Kitchenham | **HOLD** | No change; the existing independent rights review remains applicable.

No modelling or confirmatory analysis was performed. No source file was replaced.

## Next action

Obtain the pinned Git tree and files at `37945fb`; preserve the full commit SHA, tree inventory, root `LICENSE`, any data-specific notices, and candidate blobs. Compare candidate files against local snapshots using SHA-256, dimensions, schema, and normalized row-level comparison. Revisit rights only for files positively identified and covered by the pinned licence.

## Sources

- Study availability statement: <https://arxiv.cnoctave.top/pdf/2611.06948#page=10>
- Study bibliography / pinned source: <https://arxiv.cnoctave.top/pdf/2611.06948#page=12>
- DASE current repository page: <https://github.com/danrodgar/DASE>
- DASE teaching-notes site: <https://danrodgar.github.io/DASE/>
- GitHub licence-detection explanation: <https://docs.github.com/en/rest/licenses/licenses>
- DASE data directory referenced by a separate effort-estimation paper: <https://www.nature.com/articles/s41598-024-63025-8>
