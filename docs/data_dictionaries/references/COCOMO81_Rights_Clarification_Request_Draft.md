# COCOMO81 Rights and Variant Clarification Request — Draft

**Potential recipients:** Tim Menzies; DASE maintainers Daniel Rodríguez and Javier Dolado.  
**Subject:** Clarification of reuse rights and licence scope for the COCOMO81 63-project dataset

Dear Professor Menzies / DASE maintainers,

I am preparing an academic research study on software development effort estimation and am auditing the provenance and reuse terms of the classic 63-project COCOMO81 dataset.

The DASE repository at commit `37945fbc20797ce85327dec10591051d7c0a1f6f` contains `datasets/effortEstimation/coc81_1_1.arff`. Its header traces the base table to Boehm (1981), *Software Engineering Economics*, pp. 496–497, as transcribed by Srinivasan and Fisher; it then identifies Tim Menzies as donor/converter and Dan Port as a correction contributor. The repository root contains a CC0 1.0 `LICENSE`, but the project cannot independently establish whether the repository authors had authority to waive all relevant upstream copyright/database rights for this particular COCOMO81 dataset.

Menzies et al. (2007), *Software Effort Estimation and Conclusion Stability*, identify COC81 as 63 COCOMO-I records, cite Boehm (1981), pp. 496–497, and point to the Unbox file `coc81modeTypeLangType.csv`. The paper describes the COCOMO model as public domain and states that COC81 and NASA93 together form a public-domain COCOMO-style data source. Tim Menzies is a co-author of that paper and is also the donor named in the PROMISE/DASE history. This is strong published evidence, but I would appreciate confirmation of the precise rights scope and authority behind that public-domain characterization.

I also found Zenodo record [10.5281/zenodo.268424](https://zenodo.org/records/268424), which identifies Tim Menzies as creator, displays CC BY 4.0 for its listed file, and contains `coc81-dem.arff` (MD5 `646444cc9cf5072f50c946a6869df546`). The record's change log says JPL experts added expected defects and months in 2010 to create `coc81-dem`. A 2023 CoBRA paper lists Unbox `COC81` and Zenodo `Coc81-dem` as separate dataset entries. I therefore do not assume the CC BY 4.0 grant automatically covers the DASE `coc81_1_1.arff` or local 19-column CSV variant.

Could you please clarify:

1. Was the 2007 paper's public-domain characterization intended to apply to the complete 63-record COC81 table at the Unbox URL, including its effort values and all multiplier columns?
2. Does the DASE `coc81_1_1.arff` base table (first numeric data block) represent the same COC81 material and fall within the public-domain status you described, or is the DASE root CC0 notice intended to cover it independently?
3. Who has authority over any relevant upstream rights associated with Boehm (1981), the Srinivasan–Fisher transcription, and the Unbox/DASE conversions? If those rights are not held by you or DASE, could you point me to the relevant rights holder or source permission?
4. May the 63-record base COC81 table be used for non-commercial academic analysis and publication of derived statistical/model results? Are there required citations/attribution or restrictions on redistributing raw or modified versions?

The purpose of the inquiry is to use the correct source version and comply with the rights terms. I will not redistribute the raw dataset, and I will keep modelling on hold until the rights scope is clear.

Thank you for your time and clarification.

Best regards,  
[Your name]  
[Institution / research group]
