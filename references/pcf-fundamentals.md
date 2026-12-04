# PCF fundamentals (what the framework is, and what it is not)

Source for everything in the "As stated by APQC" sections: *APQC Process Classification Framework (PCF), Cross-Industry, Version 8.0, February 2026* (PDF K016809). Sections marked **Skill guidance** are interpretation, not APQC text.

## Contents
1. As stated by APQC: purpose, history, scope
2. The five levels
3. Numbering: two identifiers, and which one to trust
4. Operating processes vs management and support services
5. Licence and attribution (a condition of use)
6. What the PDF does not contain
7. Skill guidance: what the PCF is not
8. Where process management practice lives

## 1. As stated by APQC: purpose, history, scope
- The PCF is a taxonomy of cross-functional business processes, intended to allow objective comparison of organisational performance within and among organisations. It is an open standard developed by APQC and its member companies to support improvement through process management and benchmarking, regardless of industry, size or location.
- It organises operating and management processes into **13 enterprise-level categories**, with process groups and, in APQC's words, "more than 1,000 processes and associated activities". (The v8.0 PDF actually enumerates 2,021 numbered elements; see `cross-industry-v8-map.md`.)
- It is industry-neutral on purpose, so organisations can see their processes from a cross-industry viewpoint and compare "out of the box". APQC also publishes industry-specific versions.
- It underpins APQC's Open Standards Benchmarking (OSB) database; associated measures and benchmarking surveys are available from APQC (www.apqc.org/pcf, www.apqc.org/osb).
- History: conceived as a common language for benchmarking; initial design involved APQC and 80+ organisations; first released 1992; most content updated since; enhanced in 2014. The PCF is written in United States English.

## 2. The five levels
| Level | Name | APQC's description (paraphrased) | Example in v8.0 |
|---|---|---|---|
| 1 | Category | Highest level of process in the enterprise, in general groupings | 11.0 Manage Enterprise Risk, Compliance, Remediation and Resiliency (16437) |
| 2 | Process group | Groups of processes that are part of executing a category | 11.1 Manage enterprise risk (17060) |
| 3 | Process | A single process, which may include variants and rework in addition to its core elements | 11.1.3 Manage business unit and function risk (17462) |
| 4 | Activity | A key step performed to execute a process | 11.1.3.3 Develop mitigation plans for risks (16458) |
| 5 | Task | An element of work within an activity; fine-grained and may vary widely across industries | 11.1.3.3.1 Assess adequacy of insurance coverage (18129) |

Depth is uneven by design. In v8.0, 114 of 362 Level 3 processes are leaves, and categories 10 and 12 stop at Level 4. Never pad a branch to reach five levels.

## 3. Numbering: two identifiers, and which one to trust
Every element has (a) a **hierarchical number** such as `11.1.3.3.1` and (b) a **5-digit reference number** such as `(18129)`.

APQC states that the 5-digit number "will always refer to the conceptual definition of the process element": the element's wording and exact definition may change between versions, but conceptually the decomposition stays consistent, and a **new 5-digit number is assigned if the definition substantially changes**.

**Skill guidance:** treat the 5-digit ID as the preferred join key and the hierarchical number as a version-specific address. When comparing across versions or industries, join on ID *and then compare the names*; when talking to people, show both. Always record the framework version beside any number. A few IDs legitimately appear at two numbers in v8.0 (see `source-quirks.md`).

**Evidence on how well IDs hold:** the OSB glossary quotes 24 references in PCF v6.0.0 numbering. Against v8.0, 20 kept the same name but moved number (finance went from category 8 to 9), 3 changed name (two of them materially: ID 10297 "Record receipt of goods" is now "Reconcile purchase orders"; ID 10775 "Report on profitability" is now "Perform cost of sales analysis"), and 1 ID is gone. So an ID join gives a strong candidate, never proof of the same meaning; report mismatches. A 2014 APQC case study (Pearson, education PCF) likewise puts finance at section 8.0, consistent with the older numbering. Details: `osb-glossary.md` section 3 and `case-studies.md`.

## 4. Operating processes vs management and support services
APQC's overview graphic splits the 13 categories: **Operating Processes** are 1.0 Develop Vision and Strategy, 2.0 Develop and Manage Products and Services, 3.0 Market and Sell Products and Services, 4.0 Manage Supply Chain for Physical Products, 5.0 Deliver Services, 6.0 Manage Customer Service. **Management and Support Services** are 7.0 Human Resources, 8.0 Information Technology, 9.0 Financial Resources, 10.0 Acquire, Construct and Manage Assets, 11.0 Enterprise Risk, Compliance, Remediation and Resiliency, 12.0 External Relationships, 13.0 Develop and Manage Business Capabilities.

## 5. Licence and attribution (a condition of use)
APQC grants a perpetual, worldwide, royalty-free licence to use, copy, publish, modify and create derivative works of the PCF, **provided all copies and derivative works carry this attribution**:

> APQC Process Classification Framework (PCF) is an open standard developed by APQC, a nonprofit that promotes benchmarking and best practices worldwide. The PCF is intended to facilitate organizational improvement through process management and benchmarking, regardless of industry, size, or geography. To download the full PCF or industry-specific versions of the PCF, as well as associated measures and benchmarking, please visit www.apqc.org/pcf.

Copyright line: © 2026 APQC. ALL RIGHTS RESERVED. Feedback address printed in the document: pcf_feedback@apqc.org.

**How the skill honours this:** any deliverable that reproduces PCF names, numbers or structure (registers, landscape diagrams, decks, reports, BPMN packs) carries the attribution above, plus the framework name and version. `scripts/pcf.py export` and `landscape` embed it automatically. A BPMN `<documentation>` tag may use the short form (`APQC PCF v8.0 ...`), but the pack's cover note, footer or appendix must carry the full text. Industry versions published later may carry their own wording: read each PDF's licence page when loading it.

## 6. What the PDF does not contain
- **No definitions** of process elements, **no measures/metrics**, **no benchmarking data**. APQC distributes those separately: its April 2026 PPM deck lists PCF v8.0 in Excel and PDF and a "PCF Version 8.0 Process Definitions and Key Measures Collection" (whether free or member-only is not stated). Never invent an "APQC definition"; describe an element from its name and position, and say so. If the user can supply the Excel version or the definitions collection, ingest it as extra data (see `industry-frameworks.md` section 5). The OSB glossary (`osb-glossary.md`) defines 973 benchmarking terms but is *not* a PCF-element dictionary: 24 terms cite PCF nodes and 20 of those only say "See PCF ...".
- No industry variants *in that PDF*: they are separate APQC PDFs. Eighteen industry editions and the NACE corrosion edition are loaded as separate datasets (`industry-frameworks.md`); the numbers and category names quoted in this file are for cross-industry v8.0 only.
- No sequence or flow. The PCF classifies; it does not say what happens first.

## 7. Skill guidance: what the PCF is not
- Not a process map: it is a taxonomy. Children are not steps in order, even when numeric order looks like a lifecycle. (APQC publishes end-to-end process maps *built on* the PCF as a separate collection; see `process-management-practice.md`.)
- Not a capability model: PCF elements are verb-noun processes. A capability map built from it needs noun-form names and should say it is derived (see `bpmn-integration.md`).
- Not an org chart or a system landscape: one process may span many teams and systems.
- Not prescriptive: it never says how a process should be done, only what to call it and where it sits.

## 8. Where process management practice lives
The PCF names the processes, including how process management itself is done (13.1 Manage business processes, 13.4 Manage change). For APQC's practice model (the Seven Tenets), its 2026 survey findings and its other resources, read `process-management-practice.md`.
