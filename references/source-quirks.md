# Source quirks in PCF Cross-Industry v8.0 (and how the dataset handles them)

Found while extracting the PDF (K016809, February 2026) and reconciling it. Reconciliation result: the raw text contains 2,022 five-digit ID occurrences; the dataset holds 2,021 nodes; the difference is exactly one element the PDF lists twice. No ID in the raw text is missing from the dataset and none was added.

Each affected node carries a `flags` entry in `data/pcf_cross_industry_v8.0.json`; `pcf.py show` prints them. Dataset `name` keeps APQC's wording (after mechanical repair of line-wrap hyphens); where the source has an obvious typo, `name_clean` holds the corrected wording and deliverables should use `name_clean`.

## Contents
1. Same ID at two numbers
2. Same name, different IDs
3. Duplicate listing
4. Typos and print glitches
5. Counts and depth
6. Practical consequences
7. Inconsistencies between APQC documents
8. Older numbering in APQC's own glossary
9. Industry editions: corrections and anomalies

## 1. Same 5-digit ID at two numbers (7 IDs, 14 nodes)
APQC says the ID refers to the conceptual element, so these are one concept deliberately placed in two branches.

| ID | Name | Numbers |
|---|---|---|
| 10296 | Expedite orders and satisfy inquiries | 4.2.3.5, 4.2.4.5 |
| 10297 | Reconcile purchase orders | 4.2.3.6, 4.2.4.6 |
| 10298 | Research/Resolve order exceptions | 4.2.3.7, 4.2.4.7 |
| 11175 | Report on profitability | 9.1.2.6, 9.1.3.6 |
| 10786 | Track performance of new-customer and product strategies | 9.1.4.5, 9.1.5.5 |
| 10787 | Prepare activity-based performance measures | 9.1.4.6, 9.1.5.6 |
| 10788 | Manage continuous cost improvement | 9.1.4.7, 9.1.5.7 |

`pcf.py show <id>` returns both nodes. Consequence: joining on ID can match two rows; keep the number that fits context, and de-duplicate by ID in counts.

## 2. Same name, different IDs (so different concepts or positions)
- 4.2.4.4 and 4.2.5.4 "Create/Distribute purchase orders" (10295 vs 10302)
- 4.4.5.1.1 / 6.3.4.1.1 "Process customer request" (21619 vs 10324); 4.4.5.1.2 / 6.3.4.1.2 "Create customer profile"; 4.4.5.2.1 / 6.3.4.2.1 "Create resourcing plan and schedule": last-mile delivery (4.4.5) mirrors after-sales service (6.3.4)
- 13.6.7.2 and 13.6.7.3 "Archive content" (21687 vs 21688), consecutive siblings

Never match by name alone.

## 3. Duplicate listing
11.1.3.5 "Monitor risks" (16460) is printed twice in the PDF, once in sequence and again after 11.1.3.7. Stored once at 11.1.3.5.

## 4. Typos and print glitches (flagged in the data)
| Where | What the PDF prints | Handling |
|---|---|---|
| 3.5.3.6 | "Understand customer business and equirements" | `name_clean`: "...and requirements" |
| 6.5 | "...customer satisfacion" | `name_clean`: "satisfaction" |
| 1.1.5.3.4 | "Evaluate divesture options" | `name_clean`: "divestiture" |
| 5.4.3 | ID printed as `20077)` without the opening bracket | ID read as 20077 |
| 4.2.2 | printed "4.2.2." with a trailing period | number normalised to 4.2.2 |
| 13.10.1, 13.10.2 | number run into the name ("13.10.1Develop...") | parsed correctly |
| Page 1-2 text | "compari son", "atwww.apqc.org" | not dataset content |

## 5. Counts and depth
- APQC's overview says "more than 1,000 processes and associated activities". The numbered elements below Level 2 number 1,934 (362 processes, 1,357 activities, 215 tasks); with groups and categories the total is 2,021. Quote the exact counts from `pcf.py info` and describe APQC's figure as "more than 1,000".
- Depth is uneven (see `pcf-fundamentals.md`). Level 5 is absent from categories 10 and 12.

## 6. Practical consequences
- Key on ID, display number and version.
- When two nodes share an ID, say which one you used.
- If the client's reviewer spots a typo in a deliverable, check `name_clean` first; do not "fix" other names unprompted.
- Report new quirks you find back into this file when you load another dataset.

## 7. Inconsistencies between APQC documents
- Member count: the PCF PDFs (Feb 2026) and the Sept 2026 article say "more than 1,000" member organisations; the NACE edition (2022 copyright page) says "more than 750"; the 2019 and 2021 case studies and the April 2026 PPM deck say "more than 500" (the older figure looks like carried-over boilerplate, but no document says so). Quote with source and date, or leave it out.
- Case-study file names: `K09737_Concerta_Case_Study.pdf` contains the Concentra Analytics case study; trust the document, not the file name.
- Process-management wording: the Seven Tenets deck (Feb 2025) says "Map processes"; PCF v8.0 13.1.3.4 reads "Model and document processes". Same idea, different wording; cite the one you are quoting.
- Placement: the tenets deck lists "Establish & maintain process tools & templates" under *Tools & technology*; the PCF files the matching node (13.1.1.2) under governance (13.1.1).
- Survey sample: "150+" (Playbook) and "156 valid participants" (PPM deck) are consistent; the PPM deck gives the exact figure.

## 8. Older numbering in APQC's own glossary
The OSB glossary (Oct 2024) cites PCF nodes in **v6.0.0** numbering with stable IDs; against v8.0, 20 of 24 references moved number with the same name, 3 changed name (10297, 10775 materially; 10755 slightly), and ID 10681 is absent. Never take a number from a document without checking its version; join on ID, then compare names. Full table: `osb-glossary.md` section 3.

## 9. Industry editions: corrections and anomalies
Found while loading the 18 industry PDFs and NACE (`industry-frameworks.md`, `definitions-and-nace.md`). Every correction is either flagged on the node in the dataset (`pcf.py show` prints flags) or applied by an explicit `--fix` recorded there. Nothing was dropped silently; a first pass that did drop elements led to the collision rule described below.

**Number collisions (two different elements printed with one number), corrected from document order:**
- City Government: the ten global-trade elements are printed 9.11.1 to 9.11.10 where the group is 9.12 (so they are 9.12.1 to 9.12.10, IDs 14090 to 14098 and 19593); the supplier items after a doubled 4.2.3.2 are shifted (10289 to 4.2.3.3, 10290 to 4.2.3.4, 10291 to 4.2.3.5); "9.87.5.5" is 9.8.5.5.
- Upstream Petroleum: a second "13.2.3.4" (*Review and report project performance*, 16417) is 13.2.3.5.
- Airline: a second "13.2.3.3.5" (*Realign and refresh project management strategy*, 11133) is 13.2.3.4.6.
- Healthcare Provider: "3.9.3 Analyze data" is 13.9.3.
- NACE Corrosion: a second "3.2.2.4" (*Determine projected ROI for marketing investment*, 17683) is 3.3.2.4.

**Printing and layout anomalies handled by the loader (flagged):**
- Many v7.2.x PDFs print one ID as "163850" (six digits) for 16385; read as 16385, flagged `source_typo`.
- Banking prints a stray second number ("11.1.5.1 11.1.4.6 Report disclosure..."); Automotive repeats a category number in its header ("2.0 2.0 Develop New Vehicles"); Telecom prints categories 10 and 12 without ".0".
- Entries that wrap across the column break leave their tail at the top of the next column (Property and Casualty, Life Sciences, Broadcasting); the tail was moved back to its entry and flagged.
- NACE: IDs with broken brackets ("(20846", "(16404 )"); page 104's text layer is damaged (rebuilt from the content stream, 8 elements flagged).
- **Telecom (2008 edition):** 216 element names had broken "fi/fl" ligatures ("Defi ne", "fi nancial") and were repaired only where the merged word occurs elsewhere in the corpus; each repair is flagged with the printed wording. It also lists 28 elements twice (identical repeats, stored once).

**Elements without a 5-digit ID:** Telecom 1, Upstream Petroleum 1, NACE 2 (the last two are *Identify external safety concerns* and *Indentify reputation perception*, the typo being the source's).

**Numbering gaps** remain as warnings, because industry editions have real ones (for example 13.2.3.2 in Upstream, 13.2.3.4 in Airline).

**Shared IDs within one edition** (one ID at two numbers) occur in most editions, as in cross-industry (`1.` above).

**Dates and names:** the Telecom file name says 2025 but the PDF is a November 2008 edition (version 5.0.2); its file name also begins with a placeholder ("_xxxxx_"); the NACE file is dated April 2023 but the edition is December 2018 with a 2022 copyright line.

**The collision rule.** An early pass kept the first element for any repeated number, which silently dropped real elements (for example City Government's global-trade items). The loader now stops on any collision of *different* elements and requires an explicit `--fix <number>:<ID>=<number>`; only identical repeats (same name and ID) are treated as duplicate listings.
