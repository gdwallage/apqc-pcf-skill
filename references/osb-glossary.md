# APQC Open Standards Benchmarking (OSB) Glossary

Source: **K009983**, *APQC Open Standards Benchmarking Glossary* (user-supplied). Footer: "© 2024 APQC", "Generated on 10/31/2024"; the PDF was created 9 January 2025; 96 pages. Loaded as `data/osb_glossary_2024.json`: **973 terms**, each with title and definition. Query it with `python <skill-dir>/scripts/pcf.py gloss`.

## Contents
1. What the glossary is, and what it is not
2. Shape of the content
3. The 24 PCF cross-references, crosswalked to v8.0
4. What the crosswalk teaches about PCF numbers and IDs
5. How to use it
6. Licence and quoting
7. Commands

## 1. What the glossary is, and what it is not
It defines the terms used in APQC's benchmarking: measure names and the process vocabulary behind them (for example *Agent Occupancy Rate*, *Accruals*, *Active Supplier*, *Activity-Based Costing*). It is an A-Z table of Title and Definition (no entries under Y).

It is **not** a dictionary of PCF elements. Only 24 of the 973 terms carry a PCF reference, and 20 of those 24 are *pointer-only* entries whose entire "definition" is "See PCF CrossIndustry_v600 PCFID: ... Name: ..." with no text defining the element. So the loaded data still has no APQC definitions for PCF processes; the gap described in `pcf-fundamentals.md` section 6 stands.

## 2. Shape of the content
- 973 terms, about 42 words per definition on average; most-populated letters P (121), C (106), S (89), D (79).
- About 71 definitions are formula-style ("divided by", "calculated as", "multiplied by", "percent of", "ratio of"): these give the calculation for a benchmarking measure, such as accurate documentation rate or agent utilisation rate.
- Mixed vocabulary across the PCF categories: finance and accounting terms, customer service contact-centre measures (agent, occupancy, schedule adherence), supply chain and logistics, HR, IT service and application support, and project management terms such as actual cost (AC).
- Some titles are oddities carried from the source survey: for instance one title is a full survey question about service level, and some entries add a context tag such as "(HR)".
- The glossary is a Word export (no document structure beyond the table); the loaded terms were rebuilt from the table layout and checked (973 titles, alphabetical order intact, no empty definitions, and all 24 PCF references captured).

## 3. The 24 PCF cross-references, crosswalked to v8.0
The glossary prints each reference as `PCF CrossIndustry_v600 PCFID: <id> Hierarchy ID: <number> Name: <name>`, that is **PCF v6.0.0** numbering. The table resolves each by 5-digit ID against the loaded v8.0 dataset (live result of `pcf.py gloss --refs`).

| Glossary term | PCF ID | v6.0 number (as printed) | v8.0 number | Result |
|---|---|---|---|---|
| Accounting Record | 10879 | 8.6.1.11 | 9.6.1.11 | same name, renumbered |
| Assess Customer and Product Profitability (pointer only) | 10782 | 8.1.4.1 | 9.1.5.1 | same name, renumbered |
| Cash Flow Forecast (pointer only) | 10896 | 8.7.2.4 | 9.7.2.4 | same name, renumbered |
| Define and Communicate Code of Ethics (pointer only) | 10915 | 8.8.1.2 | 9.8.1.2 | same name, renumbered |
| Determine Critical Activities (pointer only) | 10780 | 8.1.3.3 | 9.1.4.3 | same name, renumbered |
| Determine Key Cost Drivers (pointer only) | 10778 | 8.1.3.1 | 9.1.4.1 | same name, renumbered |
| Evaluate New Products (pointer only) | 10783 | 8.1.4.2 | 9.1.5.2 | same name, renumbered |
| Manage Asset Resource Deployment and Utilization (pointer only) | 10781 | 8.1.3.4 | 9.1.4.4 | same name, renumbered |
| Manage Continuous Cost Improvement (pointer only) | 10788 | 8.1.4.7 | 9.1.4.7/9.1.5.7 | same name, renumbered |
| Manage Taxes (pointer only) | 10736 | 8.9 | 9.9 | same name, renumbered |
| Measure Cost Drivers (pointer only) | 10779 | 8.1.3.2 | 9.1.4.2 | same name, renumbered |
| Perform Inventory Accounting (pointer only) | 10774 | 8.1.2.1 | 9.1.3.1 | same name, renumbered |
| Perform Product Costing (pointer only) | 10776 | 8.1.2.3 | 9.1.3.4 | same name, renumbered |
| Prepare Activity-based Performance Measures (pointer only) | 10787 | 8.1.4.6 | 9.1.4.6/9.1.5.6 | same name, renumbered |
| Prepare Periodic Budgets and Plans (pointer only) | 10772 | 8.1.1.2 | 9.1.2.2 | same name, renumbered |
| Prepare Periodic Forecasts (pointer only) | 10773 | 8.1.1.3 | 9.1.2.4 | same name, renumbered |
| Production Defects per 1,000 Function Points | 10681 | 7.5.5.1 | absent | **ID absent in v8.0** (v6.0 "Understand upkeep/enhance requirements and defect analysis") |
| Record Receipt of Goods (pointer only) | 10297 | 4.2.3.6 | 4.2.3.6/4.2.4.6 | **NAME DIFFERS, same number**: v6.0 "Record receipt of goods" vs v8.0 "Reconcile purchase orders" |
| Report on Internal Controls Compliance (pointer only) | 10764 | 8.8.3 | 9.8.3 | same name, renumbered |
| Report on Profitability (pointer only) | 10775 | 8.1.2.5 | 9.1.3.3 | **NAME DIFFERS, renumbered**: v6.0 "Report on profitability" vs v8.0 "Perform cost of sales analysis" |
| Report Payroll Taxes | 10755 | 8.5.3 | 9.5.3 | **NAME DIFFERS, renumbered**: v6.0 "Process payroll taxes" vs v8.0 "Manage and process payroll taxes" |
| Retail Deposit Accounts | 10800 | 8.2.3.2 | 9.2.3.2 | same name, renumbered |
| Returned Products (pointer only) | 10352 | 4.5.2.4 | 4.4.2.4 | same name, renumbered |
| Track Performance of New Customer and Product Strategies (pointer only) | 10786 | 8.1.4.5 | 9.1.4.5/9.1.5.5 | same name, renumbered |

Summary: 23 of the 24 IDs exist in v8.0. 20 are renumbered with the same name. Three carry a changed name (10297, 10775, 10755). One (10681) is absent from v8.0.

## 4. What the crosswalk teaches about PCF numbers and IDs
1. **Numbers move between versions; IDs mostly hold.** Finance references printed as 8.x in v6.0 sit at 9.x in v8.0, so category numbering shifted by one for finance; within 9.1 the groups also moved (for example v6.0 8.1.2.1 is now 9.1.3.1, and 8.1.4.x is now 9.1.5.x). One logistics reference moved from 4.5.2.4 to 4.4.2.4. Any document that quotes a PCF number without a version is unsafe; this glossary is a live example.
2. **An ID is a strong join key, not a proof of identical meaning.** APQC says an ID refers to the conceptual definition and a new ID is issued if the definition substantially changes. The evidence here: 20 of 23 matches kept identical names, but two matches carry materially different names: ID 10297 was "Record receipt of goods" in v6.0 and is "Reconcile purchase orders" in v8.0; ID 10775 was "Report on profitability" and is "Perform cost of sales analysis" (v8.0 also has an "Report on profitability" under a different ID, 11175). Treat an ID join as a *candidate* match and compare the names before asserting equivalence; report mismatches, do not smooth them over.
3. **IDs can disappear.** ID 10681 (v6.0 7.5.5.1, "Understand upkeep/enhance requirements and defect analysis") is not in v8.0.
4. **Sources date themselves by their numbering.** If a user's document uses numbers that do not exist in v8.0, or exist with a different name, it is probably quoting an older version; use the ID if present, else ask which version.

## 5. How to use it
- **Interpret an unfamiliar measure or process term** in a client document: `pcf.py gloss "<term>"` or `gloss --search "<words>"`. Quote the definition with attribution, in short extracts; paraphrase the rest.
- **KPI work with BPMN or improvement analysis:** when naming a measure (cycle time, rate, utilisation), look for the glossary's definition first so the client's KPI wording matches APQC's. If the glossary has no entry, say so; do not invent a formula and call it APQC's.
- **Resolve an old PCF reference** (v6.0 numbers from a legacy document): join by ID with `pcf.py show <id>`, then compare names as in section 4.
- **Link a PCF node to glossary terms:** `pcf.py gloss --pcf <ref>` returns terms that cite that node's ID; absence tells you nothing, because only 24 terms carry a PCF link.
- Not a benchmark source: the glossary has no values. Benchmarks sit in APQC's OSB database (see `process-management-practice.md` section 6); never quote benchmark numbers unless the user supplies them.

## 6. Licence and quoting
The PDF's footer states only "© 2024 APQC". Unlike the PCF PDF, it does **not** include a licence to copy or create derivative works. Treat the glossary as APQC copyright material the user supplied for their own project: use it to answer questions, quote definitions sparingly with attribution ("APQC OSB Glossary, 2024"), and check APQC's terms before reproducing definitions in client deliverables or sharing this skill outside the organisation. The PCF's attribution text applies to PCF content, not automatically to glossary text.

## 7. Commands
```bash
python <skill-dir>/scripts/pcf.py gloss "Accruals"                 # exact term (full definition)
python <skill-dir>/scripts/pcf.py gloss "agent occupancy"          # best matches (or the one clear hit)
python <skill-dir>/scripts/pcf.py gloss --search "contact handling time" -n 10
python <skill-dir>/scripts/pcf.py gloss --refs                     # all 24 PCF links with v8.0 crosswalk
python <skill-dir>/scripts/pcf.py gloss --pcf 9.2.4                # terms citing a PCF node (by ID)
```
