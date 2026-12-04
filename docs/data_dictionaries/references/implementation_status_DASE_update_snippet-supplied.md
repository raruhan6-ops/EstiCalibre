## DASE rights-source audit — 4 December 2026

**Status:** Partially verified; existing rights gates remain active.

- Confirmed the study cites `danrodgar/DASE`, commit `37945fb`, retrieved 17 October 2026, and states that its four retrieved datasets were released under CC0 1.0.
- The study's four datasets are Kitchenham, Desharnais, China, and Maxwell. It does not list COCOMO81.
- The current DASE GitHub `main` page displays a root CC0-1.0 license and a `datasets` directory. This does not establish the contents or license scope of pinned commit `37945fb`.
- DASE's teaching-notes website separately states CC BY-NC-ND 3.0 for the notes; do not conflate this notice with the repository data files.
- Local comparison targets fingerprinted: `COCOMO-81.csv` (63 × 19; SHA-256 `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78`) and `Desharnais.csv` (81 × 13; SHA-256 `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64`).
- Pinned tree retrieval, dataset-blob comparison, and confirmation that CC0 covers the exact files remain pending. No DASE file was substituted; no model was fitted.

**Active next actions:** Retrieve the full tree and root `LICENSE` at `37945fb`; identify the exact COCOMO81 and Desharnais candidates and any file-specific notices; hash and compare the candidate blobs against the local snapshots by bytes, schema, and normalized rows; assess the licensor's authority over third-party data. Keep COCOMO81 and Desharnais blocked until exact-file reuse terms are verified. Keep Kitchenham on hold.
