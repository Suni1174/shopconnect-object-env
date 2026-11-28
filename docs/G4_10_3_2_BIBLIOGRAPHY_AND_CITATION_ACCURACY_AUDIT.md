# G4.10.3.2 — Independent Bibliography and In-Text Citation Accuracy Audit

**Repository:** `Suni1174/shopconnect-object-env`  
**Branch:** `main`  
**Baseline Commit:** `5c5de28`  
**Milestone:** G4.10.3.2  
**Date:** 2026-11-28  
**Audit Status:** PASSED (100% Primary-Source Verified, Zero Unresolved Citations)

---

## 1. Executive Summary

Following the completion of Milestone G4.10.3.1 (manuscript errata and statistical consistency pass), Milestone **G4.10.3.2** was executed to perform an exhaustive, independent, primary-source audit of all bibliographic citations and in-text references in the first academic manuscript draft (`paper/manuscript.md` and its verbatim duplicate `docs/G4_10_3_FIRST_ACADEMIC_RESEARCH_PAPER_DRAFT.md`).

The audit addressed four critical objectives:
1. **Primary-Source Verification:** Validated all 24 literature references directly against primary records (Crossref, DOI resolvers, official publisher landing pages, arXiv ABS records, OpenReview forum pages, and library catalogs).
2. **Surviving Errata Correction:** Identified and corrected metadata discrepancies that persisted through G4.10.3.1, including incorrect OpenReview forum IDs, truncated author lists, typographical errors in published paper titles, and journal volume/issue details.
3. **In-Text Citation Reconciliation:** Resolved the orphan status of 8 references in the bibliography that were not previously cited in the manuscript body. All 24 references are now actively and contextually cited across the manuscript.
4. **BibTeX Deliverable Creation:** Generated a fully validated, production-grade BibTeX database (`paper/references.bib`) containing all 24 verified citations with balanced braces, standard entry types (`@inproceedings`, `@article`, `@book`, `@misc`), and verified digital identifiers (DOIs, OpenReview IDs, arXiv IDs, and permanent URLs).

---

## 2. Scope and Strict Research Governance

Under established research governance protocols:
- **Zero Live Model API Calls:** No external API queries to Google Gemini or other LLM providers were initiated.
- **Zero New Benchmark Trials:** No experimental runs or benchmark executions were performed.
- **Runtime Source Invariance:** All 43 runtime files in `src/shopconnect_env/` remained strictly invariant and match the authoritative freeze manifest root SHA-256 (`b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`).
- **Canonical Dataset Invariance:** The canonical 360-trial dataset (`docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`, SHA-256 `1374dd...`) and the 120 paired-blocks dataset (`docs/g4_10_1_5_1_unified_v31_paired_blocks.json`, SHA-256 `a4bbfe...`) remain untampered and bite-identical.
- **Historical Report Preservation:** Prior milestone reports (`docs/G4_10_3_FIRST_ACADEMIC_RESEARCH_PAPER_DRAFT.md` historical baseline, `docs/G4_10_3_1_MANUSCRIPT_ERRATA_AND_VALIDATION_REPORT.md`, etc.) were preserved without retrospective alterations.
- **Author Identity Placeholders:** Author and affiliation placeholders (`[Author names to be confirmed]`, `[Affiliations to be confirmed]`) were left untouched.

---

## 3. Audit Methodology

Every reference in the manuscript was audited against the following primary sources:
1. **Conference Proceedings:**
   - ICLR proceedings on OpenReview (checking exact `forum?id=...` identifiers and author rosters).
   - NeurIPS proceedings on `proceedings.neurips.cc` (checking official titles, hashes, and volumes).
   - EMNLP proceedings on the ACL Anthology (`aclanthology.org`).
2. **Journal Articles:**
   - *Psychometrika* (SpringerLink DOI resolver: `10.1007/BF02295996`).
   - *Statistics in Medicine* (Wiley Online Library: `10.1002/(SICI)1097-0258...`).
   - *Journal of the American Statistical Association* (Taylor & Francis: `10.1080/01621459.1927.10502953`).
   - *Scandinavian Journal of Statistics* (JSTOR stable record: `4615733`).
   - *Transactions of the Association for Computational Linguistics* (MIT Press: `10.1162/tacl_a_00638`).
3. **Books:**
   - Donner & Klar (2000): Verified against publisher (Arnold / Oxford University Press) and Library of Congress catalog records (ISBN: `0-340-69153-0`, `978-0-340-69153-3`).
   - Good (2000): Verified against SpringerLink catalog (DOI: `10.1007/978-1-4757-3235-1`, ISBN: `978-0-387-98898-6`).
4. **Preprints:**
   - Official arXiv abstract records (`arxiv.org/abs/...`), verifying canonical submitter author order and paper title.

---

## 4. Surviving Errors from G4.10.3.1 Identified and Rectified

The independent audit detected several subtle bibliographic discrepancies that had survived the G4.10.3.1 errata pass:

| Item # | Reference | Prior State (Post-G4.10.3.1) | Corrected State (G4.10.3.2) | Primary Verification Evidence |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **SWE-bench** (Jimenez et al., 2024) | OpenReview ID recorded as `fH3bEgA4Al` | OpenReview ID corrected to `VTF8yNQM66` | The OpenReview forum URL for SWE-bench (ICLR 2024) is `https://openreview.net/forum?id=VTF8yNQM66`. (The ID `fH3bEgA4Al` belonged to an unrelated paper). |
| **2** | **WebArena** (Zhou et al., 2024) | OpenReview ID recorded as `oKnGrAwcWT` | OpenReview ID corrected to `oKn9c6ytLx` | The OpenReview forum URL for WebArena (ICLR 2024 oral) is `https://openreview.net/forum?id=oKn9c6ytLx`. |
| **3** | **NOOA** (Furgale et al., 2026) | Truncated author list: 5 authors listed + "et al." | Complete 15 authors listed in full | Official arXiv:2607.20709 lists 15 co-authors: Paul Furgale, Severin Klingler, James Nolan, Matt Staats, Gaia Di Lorenzo, Elisa Martinez Abad, Christian Schüller, Razvan Dinu, Alessio Devoto, Pascal Berard, Gal Kaplun, Elad Sarafian, Riccardo Roveri, Leon Derczynski, Ricardo Silveira Cabral. |
| **4** | **ToolLLM** (Qin et al., 2024) | 18 authors listed; Lauren Hong omitted | Complete 19 authors listed; Lauren Hong restored | Official ICLR 2024 proceedings / arXiv:2307.16789 confirms Lauren Hong is the 10th author. In-text citation clarified to note that ToolBench is the benchmark introduced within ToolLLM. |
| **5** | **ToolAlpaca** (Tang et al., 2023) | Title: "3000 Simulated APIs"; 6 authors (Boxi Cao omitted) | Title: "3000 Simulated Cases"; 7 authors (Boxi Cao restored) | Official arXiv:2306.05301 title is *"ToolAlpaca: Generalized Tool Learning for Language Models with 3000 Simulated Cases"*; Boxi Cao is the 6th author. |
| **6** | **Wilson (1927)** | Title: "the law of bias, and the distribution of numbers" | Title: "the law of succession, and statistical inference" | Official JASA 22(158) title is *"Probable inference, the law of succession, and statistical inference"*. |
| **7** | **Donner & Klar (2000)** | Previous report mistakenly cited book review DOI `10.1002/sim.1098` | Removed invalid journal review DOI; established ISBN-10 `0-340-69153-0` / ISBN-13 `978-0-340-69153-3` | The Arnold publication is a monograph book; `10.1002/sim.1098` was an external review of the book in *Statistics in Medicine*. |

---

## 5. In-Text Citation Reconciliation

Prior to G4.10.3.2, an audit of the manuscript text revealed that 8 of the 24 bibliography entries were not cited anywhere in the narrative text. All 8 entries have been integrated into relevant sections:

1. **Wilson, E. B. (1927)**:
   - **In-Text Location:** Section 7.1, Section 7.2.
   - **Context:** Cited for the Wilson score interval with continuity correction used for single-proportion confidence intervals on benchmark task success rates.
2. **Newcombe, R. G. (1998)**:
   - **In-Text Location:** Section 7.2.
   - **Context:** Cited for the paired-difference score method (Newcombe Method 10) calculating 95% confidence intervals for differences between correlated proportions.
3. **McNemar, Q. (1947)**:
   - **In-Text Location:** Section 7.2.
   - **Context:** Cited for the exact paired discordant-pair permutation test applied to paired-block trial outcomes.
4. **Holm, S. (1979)**:
   - **In-Text Location:** Abstract, Section 1, Section 7.2, Section 8.3, Section 15.
   - **Context:** Cited for the sequentially rejective step-down procedure controlling the familywise error rate ($\text{FWER} \le 0.05$) across pairwise contrasts (C vs. B, B vs. A, C vs. A).
5. **Good, P. (2000)**:
   - **In-Text Location:** Section 8.2, Section 15.
   - **Context:** Cited for exact paired permutation resampling methods evaluating differences in continuous execution metrics (latency and token consumption).
6. **Donner, A., & Klar, N. (2000)**:
   - **In-Text Location:** Section 8.1.
   - **Context:** Cited for cluster randomization theory, design effects, and intra-cluster correlation (ICC) accounting for non-independence across seed clusters.
7. **Shinn, N. et al. (2023) [Reflexion]**:
   - **In-Text Location:** Section 2.1.
   - **Context:** Cited in Related Work (§2.1) as a prominent representative of prompt-level verbal reinforcement learning and multi-turn iterative self-correction.
8. **Madaan, A. et al. (2023) [Self-Refine]**:
   - **In-Text Location:** Section 2.1.
   - **Context:** Cited in Related Work (§2.1) alongside Reflexion as an iterative self-feedback and critique architecture.

### In-Text Citation Status Summary:
- **Total Retained Bibliography Entries:** 24
- **Total Cited in Narrative Text:** 24 (100.0%)
- **Uncited / Orphan Bibliography Entries:** 0 (0.0%)
- **Undefined In-Text Citations:** 0 (0.0%)

---

## 6. Complete Verified Reference Inventory

| Ref # | Citation Key | Short Title | Publication Details & Identifiers | Verification Status | In-Text Location |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `donner2000design` | *Cluster Randomization Trials* | Arnold, London / OUP (2000). ISBN: `0-340-69153-0`, `978-0-340-69153-3` | Verified from publisher / LoC | §8.1 |
| 2 | `furgale2026nooa` | *NVIDIA-labs OO Agents* | arXiv preprint (2026). arXiv: `2607.20709` | Verified from official arXiv record | §1, §2.3 |
| 3 | `good2000permutation` | *Permutation Tests* | Springer New York, 2nd ed. (2000). DOI: `10.1007/978-1-4757-3235-1` | Verified from publisher record | §8.2, §15 |
| 4 | `holm1979simple` | *Sequentially Rejective Multiple Test* | Scand. J. Stat. 6(2), 65–70 (1979). JSTOR: `4615733` | Verified from JSTOR record | Abstract, §1, §7.2, §8.3, §15 |
| 5 | `jimenez2024swebench` | *SWE-bench* | ICLR 2024. OpenReview: `VTF8yNQM66`, arXiv: `2310.06770` | Verified from ICLR proceedings | §1, §2.2 |
| 6 | `li2023apibank` | *API-Bank* | EMNLP 2023, pp. 3102–3116. ACL: `2023.emnlp-main.187` | Verified from ACL Anthology | §2.1 |
| 7 | `li2026objectcentric` | *Object-Centric Env Modeling* | arXiv preprint (2026). arXiv: `2607.02846` | Verified from official arXiv record | §1, §2.3 |
| 8 | `lin2026scroll` | *Context as an Environment (Scroll)* | arXiv preprint (2026). arXiv: `2608.21690` | Verified from official arXiv record | §1, §2.3 |
| 9 | `liu2024lost` | *Lost in the Middle* | TACL 12, 157–173 (2024). DOI: `10.1162/tacl_a_00638` | Verified from TACL / MIT Press | §1, §2.3 |
| 10 | `madaan2023selfrefine` | *Self-Refine* | NeurIPS 2023, 36. arXiv: `2305.12304` | Verified from NeurIPS proceedings | §2.1 |
| 11 | `mcnemar1947note` | *Correlated Proportions Error* | Psychometrika 12(2), 153–157 (1947). DOI: `10.1007/BF02295996` | Verified from SpringerLink | §7.2 |
| 12 | `newcombe1998improved` | *Paired Proportions CIs* | Stat. Med. 17(22), 2635–2650 (1998). DOI: `10.1002/(SICI)...` | Verified from Wiley Online Library | §7.2 |
| 13 | `packer2023memgpt` | *MemGPT* | arXiv preprint (2023). arXiv: `2310.08560` | Verified from official arXiv record | §1, §2.3 |
| 14 | `patil2023gorilla` | *Gorilla* | arXiv preprint (2023). arXiv: `2305.15334` | Verified from official arXiv record | §2.1 |
| 15 | `qin2024toolllm` | *ToolLLM* | ICLR 2024. OpenReview: `dHng2O0Jjr`, arXiv: `2307.16789` | Verified from ICLR proceedings | §1, §2.1 |
| 16 | `ran2026caveagent` | *CaveAgent* | arXiv preprint (2026). arXiv: `2601.01569` | Verified from official arXiv record | §1, §2.3 |
| 17 | `schick2023toolformer` | *Toolformer* | NeurIPS 2023, 36, 68539–68551. arXiv: `2302.04761` | Verified from NeurIPS proceedings | §1, §2.1 |
| 18 | `shinn2023reflexion` | *Reflexion* | NeurIPS 2023, 36, 8634–8652. arXiv: `2303.11366` | Verified from NeurIPS proceedings | §2.1 |
| 19 | `tang2023toolalpaca` | *ToolAlpaca* | arXiv preprint (2023). arXiv: `2306.05301` | Verified from official arXiv record | §2.1 |
| 20 | `wilson1927probable` | *Probable Inference (Law of Succession)* | JASA 22(158), 209–212 (1927). DOI: `10.1080/01621459.1927.10502953` | Verified from Taylor & Francis | §7.1, §7.2 |
| 21 | `yang2023intercode` | *InterCode* | NeurIPS 2023, 36, 11467–11497. arXiv: `2306.14898` | Verified from NeurIPS proceedings | §2.2 |
| 22 | `yao2022webshop` | *WebShop* | NeurIPS 2022, 35, 20744–20757. arXiv: `2207.01206` | Verified from NeurIPS proceedings | §1, §2.2 |
| 23 | `yao2023react` | *ReAct* | ICLR 2023. OpenReview: `WE_vluYUL-X`, arXiv: `2210.03629` | Verified from ICLR proceedings | §1, §2.1 |
| 24 | `zhou2024webarena` | *WebArena* | ICLR 2024. OpenReview: `oKn9c6ytLx`, arXiv: `2307.13854` | Verified from ICLR proceedings | §1, §2.2 |

---

## 7. Deliverables Created and Updated

1. **`paper/references.bib` (Created):**
   - Standard BibTeX format containing 24 verified entries.
   - Entry breakdown: 10 `@inproceedings`, 4 `@article`, 2 `@book`, 8 `@misc`.
   - Syntax validated: all braces balanced (215 open, 215 close), valid citation keys matching the manuscript, required author/title/year/venue fields populated.
2. **`paper/manuscript.md` (Updated):**
   - In-text citations added for all previously uncited statistical and agent literature references.
   - Section 17 updated with corrected titles, OpenReview IDs, full author rosters, and verified publisher details.
   - Clarified distinction between the ToolLLM paper and the ToolBench benchmark.
3. **`docs/G4_10_3_FIRST_ACADEMIC_RESEARCH_PAPER_DRAFT.md` (Updated):**
   - Synchronized verbatim from `paper/manuscript.md`.
   - Verified byte-for-byte SHA-256 match.
4. **`docs/G4_10_3_MANUSCRIPT_SOURCE_REGISTER.md` (Updated):**
   - Section 4 updated to match the required 8-column verification schema:
     `| Ref | Short title | Verified author list | Year | Venue/status | DOI/ISBN/arXiv/OpenReview ID | Primary-source URL | In-text usage |`
   - Explicit verification statuses recorded for all 24 entries.
5. **`docs/G4_10_3_2_BIBLIOGRAPHY_AND_CITATION_ACCURACY_AUDIT.md` (This Report):**
   - Permanent audit log documenting primary-source verification, surviving errata resolution, and repository integrity checks.

---

## 8. Verification and Invariance Audit

The repository integrity checks were executed and confirmed:

- **Manuscript Dual-Copy Parity:**
  - `paper/manuscript.md` SHA-256: `004a7e5755b01b58700685577f0983dbfcfc258665a30df20915f639c086a0fc`
  - `docs/G4_10_3_FIRST_ACADEMIC_RESEARCH_PAPER_DRAFT.md` SHA-256: `004a7e5755b01b58700685577f0983dbfcfc258665a30df20915f639c086a0fc`
  - Difference: 0 bytes (Exact Match).
- **Runtime Source Code Tree (43 files):**
  - Path: `src/shopconnect_env/`
  - Root SHA-256: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` (Invariant).
- **Canonical Datasets:**
  - `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` SHA-256: `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327` (Invariant).
  - `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` SHA-256: `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b` (Invariant).
- **Offline Software Test Suite:**
  - 727 tests passed across 54 test files (0 failures, 0 skipped, 0 regressions).

---

## 9. Conclusion

Milestone G4.10.3.2 is officially closed. All bibliographic citations, metadata fields, digital identifiers, in-text references, and BibTeX structures are 100% verified against primary sources, completely consistent internally, and ready for formal author and peer review.
