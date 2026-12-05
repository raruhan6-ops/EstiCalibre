# EstiCalibre — COCOMO81 Rights and Provenance Update

**Version:** 0.2  
**Date:** 2026-12-05  
**Decision:** HOLD — further rights authority/variant verification required.  
**Scope:** Base 63-project COCOMO81 table used in DASE `coc81_1_1.arff` and local `COCOMO-81.csv`; distinguish from Zenodo's `coc81-dem.arff`.

## 1. Exact data identity and provenance currently established

The DASE commit `37945fbc20797ce85327dec10591051d7c0a1f6f` contains `datasets/effortEstimation/coc81_1_1.arff`. Its header says the 63-project table is based on Barry Boehm, *Software Engineering Economics* (1981), pp. 496–497, Table 29-1; transcribed by Srinivasan and Fisher; converted by Tim Menzies from the raw TSE-95 source; donated by Tim Menzies; and corrected by Dan Port in February 2008. The DASE root contains a CC0 1.0 `LICENSE`, but the DASE file's source header documents multiple upstream contributors and does not itself establish that the DASE maintainers or affirmer control all relevant upstream rights.

The first numeric data block in DASE `coc81_1_1.arff` matches the local `COCOMO-81.csv` across all 63 records × 19 fields after mapping `project_id` to `num`. DASE ARFF SHA-256: `d921cf94be8ba6f376ae34e084adf48fc3c26624ba1dbdbc0062e3e6a54dcefe`. Local CSV SHA-256: `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78`. This establishes content identity between these two variants, not rights ownership.

## 2. New published public-domain evidence

Menzies, Jalali, Hihn, Baker and Lum (2007), *Software Effort Estimation and Conclusion Stability*, provides two important statements:

- It describes COCOMO as a public-domain model with published data and baseline results (paper p. 4 in the available PDF text).
- Its appendix identifies `COC81` as exactly 63 records in COCOMO-I format, sourced from Boehm (1981), pp. 496–497, and names the Unbox download `coc81modeTypeLangType.csv`. The same appendix describes COC81 and NASA93 together as a public-domain COCOMO-style data source (paper p. 10).

This is unusually relevant evidence because Tim Menzies is a co-author of the paper and is identified as the donor in the PROMISE/DASE history. It materially strengthens the provenance and public-domain characterization of the same 63-record dataset family. It is still a scholarly statement in a paper, not a separate signed rights declaration or an explicit licence from Boehm, Fisher, Srinivasan or another identified rights holder. It does not expressly state that the DASE CC0 file or every derivative/modified variant is licensed by a person/entity with authority over all upstream rights.

Operational interpretation: record **`PUBLIC-DOMAIN CHARACTERIZATION — STRONG PUBLISHED EVIDENCE; RIGHTS-HOLDER SCOPE NOT FORMALLY CONFIRMED`**. Do not equate this label with a CC0 grant or written permission.

## 3. Zenodo `coc81-dem.arff`: relevance and licence scope

Zenodo record `10.5281/zenodo.268424` identifies Tim Menzies as creator and lists one deposited file, `coc81-dem.arff`, MD5 `646444cc9cf5072f50c946a6869df546`. The record's change log says JPL experts added expected defect counts and months in March 2010 to create `coc81-dem`; it separately records a December 2009 correction of project 32's DATA/CPLX effort multipliers and additions of project ID/development mode/header; and it records Tim Menzies' donation in February 2006. The record's Rights section displays **CC BY 4.0** for this Zenodo deposit.

A 2023 CoBRA paper lists `COC81` at the Unbox CSV URL and `Coc81-dem` at DOI `10.5281/zenodo.268424` as separate items in its data-availability statement. This supports treating them as distinct named variants rather than assuming that the Zenodo file is the exact 19-column DASE/CSV snapshot.

The file is therefore relevant: it is an augmented COCOMO81 derivative from the same dataset family and the licence is useful evidence for that deposited file. But it has not yet been downloaded and compared in this working environment; the direct download endpoint was inaccessible. Until its bytes and fields are inspected, do not claim that `coc81-dem.arff` is the same file, contains an unchanged base table, or licenses the separate DASE/Unbox CSV variant. Even if the base records match, the CC BY 4.0 metadata clearly applies to the listed Zenodo deposit; whether it can be relied on for other files requires a rights-holder interpretation, not just a data match.

## 4. Evidence register and assessment

| Evidence | What it supports | What it does not establish | Assessment |
|---|---|---|---|
| DASE root CC0 1.0 `LICENSE` at pinned commit | DASE repository-level public-domain waiver for rights held by the affirmer | Affirmer's authority over upstream Boehm/Fisher/Srinivasan content | Relevant; scope caveat remains |
| DASE ARFF header | Exact source/contributor chain and 63-row COCOMO-I variant | Licence or ownership of each upstream contribution | Strong provenance evidence |
| Menzies et al. (2007) | COC81 63-row Unbox CSV; public-domain characterization by a co-author/donor | Formal licence/waiver or rights chain for all upstream content | Strong published evidence; not formal clearance |
| Zenodo 268424 CC BY 4.0 | Licence for the listed `coc81-dem.arff` deposit | Permission for all distinct COC81 variants or DASE file without identity/scope analysis | Variant-specific evidence only |
| Feizpour et al. (2023) | Separately identifies Unbox COC81 and Zenodo Coc81-dem | Any licence on Unbox CSV | Confirms variants should not be collapsed |
| PROMISE changelog | Donation by Menzies and variant/correction chronology | Licence | Provenance/variant history only |

## 5. Current decision

**Keep COCOMO81 on hold for model fitting and confirmatory publication.** The available record now contains a strong published public-domain characterization for the exact 63-project Unbox COC81 source, but no formal written confirmation that the DASE/local version's upstream rights are cleared. This is a conservative research-governance choice consistent with the existing rights gate; it is not a finding that the dataset is necessarily restricted.

Do not redistribute the raw dataset. Do not claim that Zenodo CC BY 4.0 covers the DASE or local CSV solely because they share the COCOMO81 data family.

## 6. Exact close-out actions

1. Obtain `coc81-dem.arff` from the file link on Zenodo record `https://zenodo.org/records/268424` (5.2 kB; expected MD5 `646444cc9cf5072f50c946a6869df546`) and upload it for exact hash/schema/row comparison against DASE `coc81_1_1.arff`.
2. Ask Tim Menzies (named donor/co-author) whether his published public-domain statement was intended to include the full 63-record `COC81` source table and derived PROMISE/DASE variants, and whether he had authority to make that statement.
3. Ask the DASE maintainers whether the root CC0 notice is intended to cover `coc81_1_1.arff` and what rights basis supports that inclusion; request an upstream rights holder/source citation if not.
4. If direct confirmation is unavailable, use a documented institutional/legal determination before lifting the hold. A paper statement and public URL alone should not silently be converted into a new CC0/CC BY licence claim.
5. Separately inspect Boehm (1981), p. 496, or an authenticated facsimile to close the Project 32 source-value/version gate.

## 7. Sources

- Menzies, T., Jalali, O., Hihn, J., Baker, D. and Lum, K. (2007), *Software Effort Estimation and Conclusion Stability*, especially p. 4 and Appendix A p. 10. Available PDF: <https://citeseerx.ist.psu.edu/document?doi=2de9231bb09a00f6d4b9fda5abdfb5d5f416658a&repid=rep1&type=pdf>.
- Zenodo record 268424: <https://zenodo.org/records/268424> (file `coc81-dem.arff`, MD5 above; CC BY 4.0 displayed in Rights section).
- Feizpour, E., Tahayori, H. and Sami, A. (2023), *CoBRA without experts: New paradigm for software development effort estimation using COCOMO metrics*, DOI <https://doi.org/10.1002/smr.2569>; its data-availability statement distinguishes Unbox `COC81` from Zenodo `Coc81-dem`.
- Tera-PROMISE COC81 source/change log: <https://openscience.us/repo/effort/cocomo/coc81.html>.
- Zenodo reuse FAQ: <https://support.zenodo.org/help/en-gb/2-content/21-can-i-get-permission-to-use-a-specific-record>.
