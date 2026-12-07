# Study 3 Protocol v1.0 Lock Record

| Item | Value |
|---|---|
| Protocol | `docs/research/study3/Study3_CESAW_Protocol_v1.0.md` |
| Decision | Locked as drafted, with no changes, by the researcher (sole approver) |
| Lock time | 2026-12-07T04:11:09Z |
| Protocol SHA-256 at lock | `a22811a6e1bcb22457e7fa3d81ad1a190e06f2113ea872b664a860220924006e` |
| Hash basis | Bytes of the file as written, with LF line endings. Git on this machine may check the file out with CRLF line endings, which would produce a different hash. To verify, hash the blob as stored in Git (`git show <commit>:docs/research/study3/Study3_CESAW_Protocol_v1.0.md`), which keeps LF |
| Repository HEAD at lock | `6271ae6904a571544d00498847b55f55e6608ec5` (Gate 0–2 records and data scripts; no Study 3 pipeline code existed) |
| Governing decisions | S3-D0 to S3-D14: Gate 0 brief §8, Gate 1 record §6, Gate 2 audit §6 |
| Data version | CESAW, KiltHub article 9922697 v1 (doi 10.1184/R1/9922697.v1); file hashes in `gate1_cesaw_access_and_profile.md` §1 |
| Pre-lock data exposure | Counts, dates, completeness and structure checks only. Structure checks compared plan values with plan values, and actual values with actual values, within the same plan item, never plan with actual. No planned-versus-actual error, accuracy or performance statistic was computed on CESAW before the lock. Published aggregate CESAW fits (Jones & Nichols 2021; Liu & Liu 2026) were known and are disclosed in the Gate 0 brief §6 |

## Next gate

Gate 4: implement the protocol in isolated Study 3 configuration and code, reusing Study 2 components where they apply. Before any CESAW model run, it must pass a synthetic test suite covering:
- quarterly origin assignment and the label-availability rules (fit: started before P and completed before the origin; calibration: started in P and completed before the origin);
- no row appearing in more than one of fit, calibration and test;
- the person-task unit key and its uniqueness;
- unseen-category handling;
- log-scale conformal rank and threshold;
- CQR correction and handling of crossing quantiles;
- paired alignment of the four conditions;
- the primary cluster bootstrap (project × quarter clusters, resampled within quarter) and the comparison row-level bootstrap;
- leak-free history features for sensitivity 4;
- manifest fields, including the CESAW file-hash check;
- a runtime projection for the §5.1 runtime rule.

## Amendments

None.
