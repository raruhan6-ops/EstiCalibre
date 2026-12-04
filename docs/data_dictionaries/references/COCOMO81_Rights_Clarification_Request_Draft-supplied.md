# COCOMO81 Rights and Variant Clarification Request — Draft

**Potential recipients:** Tim Menzies; DASE maintainers Daniel Rodríguez and Javier Dolado.  
**Subject:** Clarification of reuse rights and licence scope for the COCOMO81 63-project dataset

Dear Professor Menzies / DASE maintainers,

I am preparing an academic research study on software development effort estimation and am auditing the provenance and reuse terms of the classic 63-project COCOMO81 dataset.

The DASE repository at commit `37945fbc20797ce85327dec10591051d7c0a1f6f` contains `datasets/effortEstimation/coc81_1_1.arff`. Its header traces the base table to Boehm (1981), *Software Engineering Economics*, pp. 496–497, as transcribed by Srinivasan and Fisher; it then identifies Tim Menzies as donor/converter and Dan Port as a correction contributor. The repository root contains a CC0 1.0 `LICENSE`, but the project cannot independently establish whether the repository authors had authority to waive all relevant upstream copyright/database rights for this particular COCOMO81 dataset.

I also found Zenodo record [10.5281/zenodo.268424](https://zenodo.org/records/268424), which identifies Tim Menzies as creator, displays CC BY 4.0, and lists `coc81-dem.arff` (MD5 `646444cc9cf5072f50c946a6869df546`). The record's change log notes the 2006 donation, the 2009 DATA/CPLX correction, and the 2010 JPL additions of expected defects and months. I understand that `coc81-dem.arff` may be a distinct variant from DASE `coc81_1_1.arff`.

Could you please clarify:

1. Does the CC BY 4.0 licence on Zenodo record 268424 cover the original 63-project COCOMO81 effort/multiplier table, or only the specific `coc81-dem.arff` deposit/derivative?
2. Is DASE `coc81_1_1.arff` (especially its first numeric data block) covered by that CC BY 4.0 grant or by the DASE repository's CC0 1.0 notice?
3. Are you or the DASE project authorized to license the relevant rights in the base dataset, including any applicable copyright or database rights associated with the Boehm / Srinivasan–Fisher source table? If not, could you identify the correct rights holder or permission source?
4. May the dataset be used for non-commercial academic analysis and publication of derived statistical/model results? Are there required citations, attribution statements, or restrictions on redistribution of the raw/modified data?

The purpose of the inquiry is to use the correct source version and comply with the rights terms. I will not redistribute the raw dataset, and I will keep modelling on hold until the licence scope is clear.

Thank you for your time and clarification.

Best regards,  
[Your name]  
[Institution / research group]
