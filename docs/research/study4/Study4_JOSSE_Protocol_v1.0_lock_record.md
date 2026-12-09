# Study 4 Protocol v1.0 Lock Record

| Item | Value |
|---|---|
| Protocol | `docs/research/study4/Study4_JOSSE_Protocol_v1.0.md` |
| Decision | Locked as drafted, with no changes, by the researcher (sole approver) |
| Lock time | 2026-12-09T05:33:16Z |
| Protocol SHA-256 at lock | `03c19865e2890c9a383abaa1e36a2e6039bb83fb30a262b17cc1d8e9fc8f9170` |
| Hash basis | Bytes of the file as written, with LF line endings. Git may check the file out with CRLF line endings, which gives a different hash. To verify, hash the blob stored in Git (`git show <commit>:docs/research/study4/Study4_JOSSE_Protocol_v1.0.md`) |
| Repository HEAD at lock | `6f6992c9b161514fc87502deb270828e7cbb8e26` (Gate 0–2 records, the draft protocol and config, and data, timing and audit scripts; no Study 4 pipeline code existed) |
| Governing decisions | S4-D0 to S4-D15: Gate 0 brief §9, Gate 1 record §4 and §7–8, Gate 2 audit §7 and §9 |
| Data version | JOSSE v1.0, Zenodo 10.5281/zenodo.7022735, archive SHA-256 `d6cf0c89…ed264`. Change-history and derived-file hashes in `configs/study4/josse_v1.yaml` |
| Pre-lock data exposure | Counts, dates, completeness, structure and timing checks only. The only computation involving the target was actual against actual: the work-log sum against Time Spent, as an export-integrity check. No estimate-versus-actual error, accuracy or performance statistic was computed on JOSSE by this project before the lock. Published JOSSE results (Liu & Liu 2026) were known and are disclosed in the Gate 0 brief §7 and the protocol §1 |

## Amendments

### Amendment 1 (2026-12-09): training-pool rule also requires order time before the origin

- **Affects:** protocol §4, the training-pool rule.
- **Change:** the training pool at origin O is the eligible issues with Resolved earlier than O **and order time earlier than O**. The protocol text says only "Resolved earlier than the origin".
- **Reason:** found while implementing Gate 4, by loading the issue frame (counts only). 33 eligible issues, 8 of them Class A, have an order time (estimate-set time) later than their Resolved time. Under the protocol's wording, such an issue could enter the training pool at origin Y while its order time falls in year Y, making it a test issue at the same origin. The added condition keeps every origin's fit, calibration and test sets disjoint, as the protocol requires (§4, last bullet). An issue only enters training after its estimate exists, which is the protocol's intent.
- **Unchanged:** everything else in §4, including test-set assignment by order time, the 300-issue calibration rule and the test years.
- **Timing:** recorded before any JOSSE model run (the integrity run has not started). No held-out output exists.
- **Implementation:** `src/effort_estimation/study4/design.py`; config `amendments` id 1. The runner refuses a config without it.

## Next gate

Gate 4: implement the protocol in isolated Study 4 configuration and code, reusing Study 2–3 components where they apply. Before any JOSSE model run, it must pass a synthetic test suite covering at least:
- annual origin assignment and the label-availability rule (training pool resolved before the origin; calibration = the 300 most recent by order time, ties broken by issue key);
- no issue in more than one of fit, calibration and test at an origin;
- the per-issue feature vector: values at the cutoff for Class A, exported values otherwise;
- populations P, S1 and S2 and their test sets;
- A_med (median regression) and the A_gate selection, including the tie order;
- unseen-category handling;
- log-scale conformal rank and threshold with m = 300; CQR correction and crossing counts;
- paired alignment of the six conditions;
- the cluster bootstrap (project × test-year clusters, resampled within year), the row-level bootstrap, and Holm over the four key secondaries;
- the ten sensitivities' set construction;
- input hash verification and refusal to run on mismatched data.
