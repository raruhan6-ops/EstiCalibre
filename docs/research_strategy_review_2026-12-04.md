# Research Strategy Review — 4 December 2026

## Purpose and decision

Reviewed the supplied `EstiCalibre_Updated_Research_and_Data_Strategy.md` as reference material. Its proposed checklist and research directives were not treated as user authorization to acquire restricted data, contact researchers, or run experiments. This review checks key evidence claims and records the plan changes warranted by the strategy.

**Adopt for planning:** keep China, NASA93, COCOMO81, and Desharnais as retrospective benchmark candidates; prioritize a Kitchenham source audit and a separate chronological study; keep strict ex-ante claims limited to documented field availability. Keep ISBSG optional. No model has been fit and no new dataset has been downloaded.

## Evidence review

### Kitchenham

The 2002 paper reports 145 projects, says estimators produced one or more estimates at or before project start, and says actual hours, actual delivery date, final function-point count, and other fields were added to the repository at project end. It explicitly excludes project 102 from its own model-building analyses, while also reporting the full 145-row estimate comparison. The public ARFF mirror exposes ten fields including `Actual.start.date`, `Actual.duration`, `Actual.effort`, `Adjusted.function.points`, `Estimated.completion.date`, and `First.estimate`. The ARFF is a mirror and must be pinned/audited before use.

**Correction to the supplied strategy:** the public ARFF does not have a separate field named actual completion date. `Estimated.completion.date` must not be mistaken for actual completion. Deriving completion as start date plus actual duration may be a usable proxy, but the paper/ARFF do not settle whether duration days are elapsed calendar days or another day-count convention. Validate the exact file, date arithmetic, and any inconsistencies before using it to decide whether a prior project had completed before a target start. If that cannot be resolved, restrict this dataset to the direct estimate benchmark and non-chronological retrospective use.

The paper supports the dataset-level estimation-process claim, but the public ARFF does not provide a per-row timestamp for every field. Use `First.estimate` as a direct human/organizational estimate comparator against actual effort; do not use it as an input when the goal is an independent effort estimate. `Client.code` and `Project.type` remain unresolved as model predictors until the scenario and availability evidence are stated. Keep project 102 in the data and report a prespecified with/without sensitivity, consistent with the paper’s documented treatment.

### ISBSG

Minku’s Release 10 study selected records with implementation dates and reports post-filtering subsets of 184 within-company and 826 cross-company projects, using four inputs and effort in person-hours. This establishes that a particular historical release and filtering pipeline supported date ordering; it does not establish pre-start timing for each predictor or make the historical subset reconstructible from a current release.

ISBSG’s current academic page describes discounted access as subject to approval. Its policy requires a university-based application signed by a full-time staff member, describes pre-approval/sample then a discounted purchase, prohibits sharing or publishing raw data, and requires data destruction at project completion. Therefore ISBSG remains optional and is not on the critical path. No application, purchase, or contact is authorized or required by this plan review.

### Methods and scope

- Keep retrospective benchmark results, chronology under a verified date rule, and strict ex-ante estimation distinct. A date-ordered test does not prove field-level predictor availability.
- For a Kitchenham expanding-window experiment, future projects cannot enter training or calibration. Require a minimum prior history; report targets without sufficient history, and make conformal levels unsupported when finite-sample calibration ranks require more observations than available.
- The current paired bootstrap concerns uncertainty in metric differences. A bootstrap **prediction interval** is a different estimand and requires an explicit algorithm; retain it as optional until specified.
- The suggested COCOMO baseline needs a canonical formula/version and an explicit rule for whether LOC is estimated or realized. Treat it as a later sensitivity, not a required next step.
- The attachment contains visible character-encoding corruption. Treat its text as a strategy draft and preserve a clean, reviewed project copy if it is later adopted as a formal document.

## Plan consequences

1. The plan now distinguishes retrospective results from chronology and strict ex-ante claims.
2. Kitchenham is the next candidate dataset to audit, not yet an approved modeling dataset.
3. Kitchenham chronology is gated on date/duration semantics; `Estimated.completion.date` is not an actual-end substitute.
4. ISBSG is deferred until institutional sponsorship, terms/budget, and dictionary access are feasible.
5. The original four datasets remain useful for retrospective comparative modeling, while their strict-primary feature sets remain empty.
6. No datasets were acquired, no external messages were sent, and no models or tests were run as part of this review.

## Sources checked

- Kitchenham et al. (2002), original paper: https://doi.org/10.1016/S0164-1212(02)00021-3
- Public Kitchenham ARFF mirror: https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/kitchenham.arff
- Pinned Kitchenham ARFF revision used for the local audit: https://github.com/Derek-Jones/Software-estimation-datasets/blob/c2677b2d63343e80b4cfb024dbbbe1634d88e7e8/kitchenham.arff
- Minku (2019), ISBSG Release 10 study: https://minkull.github.io/publications/MinkuEMSE2019.pdf
- ISBSG academic access: https://www.isbsg.org/academic/
- ISBSG research policy: https://www.isbsg.org/wp-content/uploads/2024/03/Research-Application-Policy-.pdf
