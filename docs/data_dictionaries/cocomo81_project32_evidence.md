# COCOMO81 project 32 verification note

Reviewed 2026-12-04. This note records an independent transcription cross-check; it does not claim direct primary-source verification.

## Check

The pinned local `data/raw/cocomo81.csv` snapshot records project 32 as `data=1.08` and `cplx=0.85`. Kelly's 1993 Naval Postgraduate School thesis labels Appendix A “COCOMO Data Set (Boehm, 1981, p. 496)” and transcribes project 32 with `DATA=1.08` and `CPLX=0.85`. The values match. The thesis describes its COCOMO data as drawn from Boehm, *Software Engineering Economics*, pages 496-497.

The PROMISE COCOMO81 page reports a December 2009 correction to project 32's DATA and CPLX values, but does not provide the replacement values. The matching Kelly transcription is useful independent corroboration, while the original Boehm page and an authenticated corrected PROMISE file remain uninspected.

The pinned DASE file `datasets/effortEstimation/coc81_1_1.arff` was also parsed from the supplied DASE archive. Its first numeric data block matches all 63x19 cells in the local CSV after mapping `project_id` to `num`; project 32 has the same values. This corroborates file identity but is not another inspection of the original Boehm page. The DASE root declares CC0 1.0, but COCOMO81 is not included in the cited study's four-dataset CC0 statement and upstream rights authority remains unresolved.

## Decision

- Record project 32 as **independently cross-checked** against a published transcription of Boehm (1981, p. 496).
- Keep the CSV's overall version status **provisional**; this evidence does not authenticate every row or the mirror's provenance.
- Keep the CSV **excluded from confirmatory analysis** pending exact-file reuse terms and remaining provenance/timing gates.
- Keep direct inspection of Boehm p. 496 or an authenticated corrected file as an optional evidence-strengthening action, not a claim already completed.
- Do not infer that the rights for a separate Zenodo `coc81-dem.arff` record apply to this GitHub CSV.

## Sources

- Kelly, M. A. (1993). *A Methodology for Software Cost Estimation Using Machine Learning Techniques*. M.S. thesis, Naval Postgraduate School. [Thesis PDF](https://upload.wikimedia.org/wikipedia/commons/0/0c/A_methodology_for_software_cost_estimation_using_machine_learning_techniques_%28IA_methodologyforso00kell%29.pdf). Appendix A, table captioned “COCOMO Data Set (Boehm, 1981, p. 496),” project 32 row.
- [tera-PROMISE COCOMO81 record and change log](https://openscience.us/repo/effort/cocomo/coc81.html).
- [Pinned CSV mirror](https://github.com/Derek-Jones/Software-estimation-datasets/blob/e3fbd4faa2a5aec94b06535369664c3ebbcbac39/COCOMO-81.csv); local snapshot SHA-256 `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78`.
- [Zenodo COCOMO81 record](https://zenodo.org/records/268424), reviewed only as the separate dataset record; its metadata is not treated as licensing evidence for the pinned GitHub CSV.
