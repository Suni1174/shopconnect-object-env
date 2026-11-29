# G4.10.3.3 — Post-Release Bibliography, BibTeX and Source-Register Concordance Correction

**Repository:** `Suni1174/shopconnect-object-env`  
**Branch:** `main`  
**Baseline Commit:** `d9ba705`  
**Milestone:** G4.10.3.3  
**Date:** 2026-11-30  
**Status:** COMPLETE (Concordance Established, BibTeX Preflight Verified, Errata Documented)

---

## 1. Executive Summary & Supersession Notice

Following the completion of Milestone G4.10.3.2, post-release inspection revealed several residual discrepancies across the manuscript bibliography, BibTeX database, source register, and previous audit report.

> [!IMPORTANT]
> **Supersession Notice:** This document serves as the formal post-release addendum to Milestone G4.10.3.2. It explicitly supersedes the provisional conclusion in `docs/G4_10_3_2_BIBLIOGRAPHY_AND_CITATION_ACCURACY_AUDIT.md` that claimed "100% primary-source verification". The original G4.10.3.2 report is preserved unamended as a historical milestone record, while this report records the authoritative, primary-record-grounded reconciliation.

Milestone **G4.10.3.3** was executed under strict read-only research governance to resolve all residual discrepancies, achieve complete concordance among all bibliography representations, and provide an honest, accurate accounting of environment capabilities and test inventories.

---

## 2. Research Governance Compliance

In accordance with mandatory research governance:
- **Zero Live Model API Calls:** No external API calls to Google Gemini or any LLM provider were made.
- **Zero Benchmark Trials:** No new experimental trials or benchmark executions were performed.
- **Runtime Source Freeze:** All 43 runtime files in `src/shopconnect_env/` remain bit-for-bit invariant against the authoritative freeze manifest root SHA-256 (`b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`).
- **Canonical Dataset Integrity:** The canonical 360-trial dataset (`docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`, SHA-256 `1374dd...`) and 120-paired-blocks dataset (`docs/g4_10_1_5_1_unified_v31_paired_blocks.json`, SHA-256 `a4bbfe...`) remain untampered and bite-identical.
- **Historical Report Preservation:** Prior reports (`G4_10_3`, `G4_10_3_1`, and `G4_10_3_2`) remain preserved as historical records without retroactive modification.
- **Author Identity Placeholders:** Author and affiliation placeholders (`[Author names to be confirmed]`, `[Affiliations to be confirmed]`) remain unaltered.

---

## 3. Residual Discrepancies and Authoritative Corrections

### 3.1 ToolLLM Author Sequence and Benchmark Clarification

- **Discrepancy:** The G4.10.3.2 source register contained an incorrect author list for ToolLLM (including extraneous names such as Shengding Lan and Wentao Chen). Furthermore, the G4.10.3.2 audit report incorrectly asserted that Lauren Hong was the 10th author.
- **Authoritative Source:** Official arXiv record [arXiv:2307.16789](https://arxiv.org/abs/2307.16789) and ICLR 2024 proceedings ([OpenReview dHng2O0Jjr](https://openreview.net/forum?id=dHng2O0Jjr)).
- **Correct 19-Author Sequence:**
  1. Yujia Qin
  2. Shihao Liang
  3. Yining Ye
  4. Kunlun Zhu
  5. Lan Yan
  6. Yaxi Lu
  7. Yankai Lin
  8. Xin Cong
  9. Xiangru Tang
  10. Bill Qian
  11. Sihan Zhao
  12. **Lauren Hong** (verified as the **twelfth** author)
  13. Runchu Tian
  14. Ruobing Xie
  15. Jie Zhou
  16. Mark Gerstein
  17. Dahai Li
  18. Zhiyuan Liu
  19. Maosong Sun
- **Correction Applied:** Updated the source register row to this exact 19-author sequence. Added explicit clarification that **ToolBench** is the benchmark/dataset introduced within the ToolLLM paper, rather than an independent publication.

### 3.2 CaveAgent Author Sequence

- **Discrepancy:** The G4.10.3.2 source register contained an incorrect and outdated author roster (listing Zefan Cai, Hao Wang, etc.).
- **Authoritative Source:** Official arXiv record [arXiv:2601.01569](https://arxiv.org/abs/2601.01569).
- **Correct 24-Author Sequence:**
  1. Maohao Ran
  2. Zhenglin Wan
  3. Cooper Lin
  4. Yanting Zhang
  5. Hongyu Xin
  6. Hongwei Fan
  7. Yibo Xu
  8. Beier Luo
  9. Yaxin Zhou
  10. Wangbo Zhao
  11. Lijie Yang
  12. Lang Feng
  13. Fuchao Yang
  14. Jingxuan Wu
  15. Yiqiao Huang
  16. Chendong Ma
  17. Yusen Huang
  18. Dailing Jiang
  19. Jianbo Deng
  20. Sirui Han
  21. Yang You
  22. Bo An
  23. Yike Guo
  24. Jun Song
- **Correction Applied:** Updated the source register to match the manuscript and BibTeX entries, which already contained this exact 24-author sequence.

### 3.3 InterCode Author Full Name

- **Discrepancy:** The second author was recorded as "Akshat Prabhakar" in BibTeX and the source register.
- **Authoritative Source:** Official NeurIPS 2023 proceedings ([hash 4b175d846fb008d540d233c188379ff9](https://proceedings.neurips.cc/paper_files/paper/2023/hash/4b175d846fb008d540d233c188379ff9-Abstract.html)).
- **Correct Author List:** John Yang, **Akshara Prabhakar**, Karthik Narasimhan, Shunyu Yao.
- **Correction Applied:**
  - Manuscript bibliography (§17, item 21): Updated to `Yang, J., Prabhakar, A. [Akshara Prabhakar], Narasimhan, K., & Yao, S.`
  - BibTeX (`paper/references.bib`): Corrected author field to `{Yang, John and Prabhakar, Akshara and Narasimhan, Karthik and Yao, Shunyu}`.
  - Source register (`docs/G4_10_3_MANUSCRIPT_SOURCE_REGISTER.md`): Corrected to `John Yang, Akshara Prabhakar, Karthik Narasimhan, Shunyu Yao`.

### 3.4 Four NeurIPS Permanent URLs Corrected

The proceedings URL hashes for four NeurIPS papers were verified directly against `proceedings.neurips.cc` and corrected across the manuscript, BibTeX, and source register:

| Citation | Publication Title | Previous URL Hash | Authoritative Proceedings URL |
| :--- | :--- | :--- | :--- |
| **Toolformer** (Schick et al., 2023) | *Toolformer: Language Models Can Teach Themselves to Use Tools* | `.../d842425e40e79ad3...` | `https://proceedings.neurips.cc/paper_files/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html` |
| **Reflexion** (Shinn et al., 2023) | *Reflexion: Language Agents with Verbal Reinforcement Learning* | `.../1b44b878bb782e69...` | `https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html` |
| **InterCode** (Yang et al., 2023) | *InterCode: Standardizing and Benchmarking Interactive Coding with Execution Feedback* | `.../242ddc9b31d8e137...` | `https://proceedings.neurips.cc/paper_files/paper/2023/hash/4b175d846fb008d540d233c188379ff9-Abstract.html` |
| **WebShop** (Yao et al., 2022) | *WebShop: Towards Scalable Real-World Web Interaction with Grounded Language Agents* | `.../82978d51be7be9a7...` | `https://proceedings.neurips.cc/paper_files/paper/2022/hash/82ad13ec01f9fe44c01cb91814fd7b8c-Abstract-Conference.html` |

Each landing page was confirmed to display the exact intended paper title and author list.

### 3.5 Good (2000) In-Text Citation Role Clarification

- **Discrepancy:** The G4.10.3.2 audit report inaccurately described Good (2000) as a methodology citation for continuous efficiency metrics (latency and tokens).
- **Actual Manuscript Usage:** Good (2000) is cited exclusively in Section 8.2 and Section 15 for task-cluster non-parametric permutation / sign-test theory, establishing that with discordance concentrated in $n=3$ task clusters, the exact two-tailed permutation p-value is mathematically bounded at $p = 0.2500$.
- **Clarification:** Continuous efficiency comparisons (Section 9, Table 5) are exploratory paired block-level t-tests. The source register was updated to explicitly document this distinction.

### 3.6 Test Inventory Correction

- **Discrepancy:** The G4.10.3.2 report asserted that tests ran "across 54 test files".
- **Authoritative Test Inventory:**
  - **727 collected test cases**
  - **35 test modules/files** located under `tests/`
  - **6 functional architectural groups**
  - Documented authoritatively in `docs/G4_10_1_8_TEST_INVENTORY.md`, `README.md`, `docs/REPRODUCING_EXPERIMENTS.md`, and `docs/G4_10_2_1_DOCUMENTATION_FACTUAL_CONSISTENCY_AUDIT.md`.
- **Clarification:** The execution of the 727 software test cases verifies the technical integrity and reproducibility of the repository codebase, but does not constitute proof of bibliographic veracity.

### 3.7 ToolLLM Author Name-Order Micro-Erratum (G4.10.3.4)

- **Discrepancy:** In `paper/manuscript.md` reference 15 (ToolLLM), the fifth author was formatted as "Lan, Y." instead of "Yan, L.". The author's name is Lan Yan (family name Yan, given name Lan). In "Lastname, Initials" bibliographic formatting, this must be rendered as "Yan, L.".
- **Authoritative Source:** Official arXiv record [arXiv:2307.16789](https://arxiv.org/abs/2307.16789) and ICLR 2024 proceedings ([OpenReview dHng2O0Jjr](https://openreview.net/forum?id=dHng2O0Jjr)).
- **Corrections Applied:**
  - `paper/manuscript.md` (ref 15): Corrected `Lan, Y.` to `Yan, L.`.
  - `docs/G4_10_3_FIRST_ACADEMIC_RESEARCH_PAPER_DRAFT.md` (ref 15): Mirrored exact correction, maintaining 100% byte-identical SHA-256 parity.
  - Confirmed `paper/references.bib` already correctly recorded `{Yan, Lan}` and `docs/G4_10_3_MANUSCRIPT_SOURCE_REGISTER.md` already recorded `Lan Yan`, requiring no modification.
  - Exhaustive search confirmed zero remaining occurrences of the incorrect "Lan, Y." form across all active bibliography representations.

---

## 4. BibTeX Preflight and Validation Scope

An environment audit confirmed that neither binary tools (`bibtex`, `biber`) nor Python parsing packages (`pybtex`, `bibtexparser`) are installed in the workspace Python environment (`.venv`).

Therefore, BibTeX validation is transparently reported as a **structural preflight verification**:
- **Entry Count:** Exactly 24 complete entries (`@inproceedings`: 10, `@article`: 4, `@misc`: 8, `@book`: 2).
- **Brace Integrity:** Exactly 215 open braces and 215 close braces; zero unclosed or mismatched delimiters.
- **Key Uniqueness:** 24 unique citation keys; zero duplicate entries.
- **Required Fields:** All entries contain valid `author`, `title`, `year`, and either `doi`, `url`, `eprint`, or `isbn`.
- **Syntax Limitations:** Full compiler-level or AST parser-level validation remains unavailable in this offline execution environment.
- **Citation Compilation Architecture:** The Markdown manuscript uses manually authored author-year in-text citations. BibTeX keys are maintained for LaTeX interoperability and are not directly compiled by a Markdown parser.

---

## 5. Concordance Matrix (24 Retained References)

Complete 1-to-1 agreement has been verified across the manuscript bibliography, `paper/references.bib`, and `docs/G4_10_3_MANUSCRIPT_SOURCE_REGISTER.md`:

| Ref | Citation Key | Verified Short Title | Publication Year | Primary Venue / Status | Verified Digital Identifier |
| :---: | :--- | :--- | :---: | :--- | :--- |
| 1 | `donner2000design` | *Cluster Randomization Trials* | 2000 | Book (Arnold / OUP) | ISBN: `0-340-69153-0` / `978-0-340-69153-3` |
| 2 | `furgale2026nooa` | *NVIDIA-labs OO Agents* | 2026 | arXiv preprint | arXiv: `2607.20709` |
| 3 | `good2000permutation` | *Permutation Tests* | 2000 | Book (Springer-Verlag) | DOI: `10.1007/978-1-4757-3235-1` |
| 4 | `holm1979simple` | *Sequentially Rejective Multiple Test* | 1979 | Scand. J. Stat. | JSTOR: `4615733` |
| 5 | `jimenez2024swebench` | *SWE-bench* | 2024 | ICLR 2024 | OpenReview: `VTF8yNQM66` |
| 6 | `li2023apibank` | *API-Bank* | 2023 | EMNLP 2023 | ACL: `2023.emnlp-main.187` |
| 7 | `li2026ocm` | *Object-Centric Env Modeling* | 2026 | arXiv preprint | arXiv: `2607.02846` |
| 8 | `lin2026scroll` | *Context as an Environment (Scroll)* | 2026 | arXiv preprint | arXiv: `2608.21690` |
| 9 | `liu2024lost` | *Lost in the Middle* | 2024 | TACL | DOI: `10.1162/tacl_a_00638` |
| 10 | `madaan2023selfrefine` | *Self-Refine* | 2023 | NeurIPS 2023 | NeurIPS 36 |
| 11 | `mcnemar1947note` | *Correlated Proportions Error* | 1947 | Psychometrika | DOI: `10.1007/BF02295996` |
| 12 | `newcombe1998improved` | *Paired Proportions CIs* | 1998 | Stat. Med. | DOI: `10.1002/(SICI)...` |
| 13 | `packer2023memgpt` | *MemGPT* | 2023 | arXiv preprint | arXiv: `2310.08560` |
| 14 | `patil2023gorilla` | *Gorilla* | 2023 | arXiv preprint | arXiv: `2305.15334` |
| 15 | `qin2024toolllm` | *ToolLLM* | 2024 | ICLR 2024 | OpenReview: `dHng2O0Jjr` / arXiv: `2307.16789` |
| 16 | `ran2026caveagent` | *CaveAgent* | 2026 | arXiv preprint | arXiv: `2601.01569` |
| 17 | `schick2023toolformer` | *Toolformer* | 2023 | NeurIPS 2023 | NeurIPS 36, pp. 68539–68551 |
| 18 | `shinn2023reflexion` | *Reflexion* | 2023 | NeurIPS 2023 | NeurIPS 36, pp. 8634–8652 |
| 19 | `tang2023toolalpaca` | *ToolAlpaca* | 2023 | arXiv preprint | arXiv: `2306.05301` |
| 20 | `wilson1927probable` | *Probable Inference (Law of Succession)* | 1927 | JASA | DOI: `10.1080/01621459.1927.10502953` |
| 21 | `yang2023intercode` | *InterCode* | 2023 | NeurIPS 2023 | NeurIPS 36, pp. 11467–11497 |
| 22 | `yao2022webshop` | *WebShop* | 2022 | NeurIPS 2022 | NeurIPS 35, pp. 20744–20757 |
| 23 | `yao2023react` | *ReAct* | 2023 | ICLR 2023 | OpenReview: `WE_vluYUL-X` |
| 24 | `zhou2024webarena` | *WebArena* | 2024 | ICLR 2024 | OpenReview: `oKn9c6ytLx` |

---

## 6. Verification and Invariance Summary

- **Manuscript Dual-Copy Parity:**
  - `paper/manuscript.md` SHA-256: `a9facd5b9e087d27278eb2d80f485ea1a4bca9b3314fafb984653d02ee9cb926`
  - `docs/G4_10_3_FIRST_ACADEMIC_RESEARCH_PAPER_DRAFT.md` SHA-256: `a9facd5b9e087d27278eb2d80f485ea1a4bca9b3314fafb984653d02ee9cb926`
  - Parity: 100% Exact Match (0 bytes difference).
- **Runtime Source Freeze Tree (43 files):**
  - Path: `src/shopconnect_env/`
  - Root Hash: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` (100% Invariant, 0 mismatches).
- **Canonical Datasets:**
  - `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` SHA-256: `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327` (Invariant).
  - `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` SHA-256: `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b` (Invariant).
- **Author Identity Placeholders:** `[Author names to be confirmed]` and `[Affiliations to be confirmed]` preserved intact.
- **Offline Software Test Suite:** 727 tests passed across 35 test files (`pytest -q`, 0 failures, 0 regressions).
