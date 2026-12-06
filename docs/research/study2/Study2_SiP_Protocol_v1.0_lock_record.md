# Study 2 Protocol v1.0 Lock Record

| Item | Value |
|---|---|
| Protocol | `docs/research/study2/Study2_SiP_Protocol_v1.0.md` |
| Decision | Locked as drafted, with no changes, by the researcher (sole approver) |
| Lock time | 2026-12-06T12:30:59Z |
| Protocol SHA-256 at lock | `590369d50491f0f8f6def480b7db4a5ca2f99a5505d4fbe6dccfb7e66b0afe8c` |
| Hash basis | Bytes of the file as written, with LF line endings. Git on this machine may check the file out with CRLF line endings, which would produce a different hash. To verify, hash the blob as stored in Git (`git show <commit>:docs/research/study2/Study2_SiP_Protocol_v1.0.md`), which keeps LF |
| Repository HEAD at lock | `65edbd53d83515ccc1ccd7e1d133d81358bb0f66` (no Study 2 pipeline code existed) |
| Governing decisions | D0–D15, `gate0_study_brief_and_prediction_contract.md` §8 and §8A |
| Data version | SiP commit `fed32c65e974bdcabd417c695508fed05f93c215`; file hashes in `gate1_release_access_register.md` §3.3 |
| Pre-lock data exposure | Counts, dates, status values, completeness and category coverage only. No estimate-versus-actual error, accuracy or performance statistic was computed on SiP before the lock. The SiP columns `TaskPerformance` and `DeveloperPerformance` were never summarised |

## Next gate

Gate 4: implement the protocol in isolated Study 2 configuration and code. Before any SiP model run, it must pass a synthetic test suite covering:
- label-availability rules for each origin;
- no task appearing in more than one of fit, calibration and test;
- unseen-category handling;
- log-scale conformal rank and threshold;
- CQR correction and handling of crossing quantiles;
- paired alignment of the four conditions;
- the bootstrap stratified by test year;
- manifest fields.

## Amendments

None.
