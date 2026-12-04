# Industry PCFs: what is loaded, how they differ, and how to choose a base

Everything in the tables below is generated from the loaded datasets (`pcf.py compare-all`, `info`); the commentary is this skill's reading of them. Each industry edition is APQC's, supplied by the user as a PDF; each dataset records its source file, SHA-256 and the licence text printed in the PDF.

## Contents
1. What is loaded
2. How the industry editions differ from cross-industry
3. The operating categories, framework by framework
4. Choosing a base framework
5. Versions, numbering and comparing across editions
6. What the loaded frameworks do not contain
7. Loading another PDF

## 1. What is loaded
Select any of these with `--framework <name>` (a unique part of the name works: `banking`, `upstream`, `payor`) or `--framework name@version`. Frameworks you build yourself appear alongside them (see `building-frameworks.md`).

| Framework (use with `--framework`) | Edition | Elements | Categories | Max level | Contributors (per PDF overview) | Aligned to |
|---|---|---|---|---|---|---|
| `cross-industry` (Cross-Industry) | v8.0, February 2026 | 2,021 | 13 | 5 | APQC (cross-industry) | n/a |
| `banking` (Banking) | v8.0, February 2026 | 2,139 | 13 | 5 | APQC (v8.0 series, February 2026) | Cross-Industry PCF v8.0 |
| `consumer-electronics` (Consumer Electronics) | v8.0, February 2026 | 2,047 | 13 | 5 | APQC (v8.0 series, February 2026) | Cross-Industry PCF v8.0 |
| `consumer-products` (Consumer Products) | v8.0, February 2026 | 2,039 | 13 | 5 | APQC (v8.0 series, February 2026) | Cross-Industry PCF v8.0 |
| `utilities` (Utilities) | v8.0, February 2026 | 2,144 | 13 | 5 | APQC (v8.0 series, February 2026) | Cross-Industry PCF v8.0 |
| `aerospace-defense` (Aerospace and Defense) | v7.2.2, March 2025 | 2,317 | 13 | 5 | APQC (subject matter expertise) | n/a |
| `airline` (Airline) | v7.2.2, March 2025 | 2,056 | 13 | 5 | IBM | Airline PCF v7.0.5 |
| `automotive` (Automotive) | v7.2.2, March 2025 | 2,172 | 13 | 5 | IBM | Automotive PCF v7.0.5 |
| `broadcasting` (Broadcasting) | v7.2.2, March 2025 | 2,018 | 13 | 5 | APQC | Cross Industry PCF v7.0.5 |
| `life-sciences` (Life Sciences) | v7.2.2, March 2025 | 1,944 | 13 | 5 | IBM | The Life Sciences PCF (earlier release; number not legible) |
| `downstream-petroleum` (Petroleum Downstream) | v7.2.2, March 2025 | 2,007 | 13 | 5 | IBM | Petroleum Downstream PCF (earlier release; number not legible) |
| `upstream-petroleum` (Petroleum Upstream) | v7.2.2, March 2025 | 1,807 | 13 | 5 | IBM | Petroleum Upstream PCF v7.0.5 |
| `property-casualty-insurance` (Property and Casualty Insurance) | v7.2.2, March 2025 | 1,996 | 13 | 6 | IBM | Property and Casualty Insurance PCF (earlier release; number not legible) |
| `city-government` (City Government) | v7.2.1, January 2019 | 2,100 | 13 | 5 | Microsoft; APQC (subject matter expertise) | Cross Industry PCF v7.2.1 |
| `education` (Education) | v7.2.1, January 2019 | 1,470 | 12 | 5 | APQC | Cross Industry PCF v7.2.1 |
| `health-insurance-payor` (Health Insurance Payor) | v7.2.1, January 2019 | 2,141 | 13 | 6 | KPMG; APQC (subject matter expertise) | Cross Industry PCF v7.2.1 |
| `healthcare-provider` (Healthcare Provider) | v7.2.1, January 2019 | 1,985 | 13 | 5 | KPMG; APQC (subject matter expertise) | Cross Industry PCF v7.2.1 |
| `retail` (Retail) | v7.2.1, January 2019 | 1,702 | 13 | 5 | Microsoft | Cross Industry PCF v7.2.1 |
| `telecom` (Telecommunications) | v5.0.2, November 2008 | 1,648 | 13 | 4 | IBM (subject matter expertise and intellectual property) | n/a |
| `corrosion-nace` (Corrosion Management (NACE)) | v1.1.1, December 2018 | 1,857 | 13 | 5 | NACE International (corrosion subject matter), APQC | Cross Industry PCF v7.2.1 (per the PDF) |

Notes on the editions:
- **v8.0 (February 2026)**: Utilities, Banking, Consumer Products, Consumer Electronics, in the same layout as the cross-industry PDF.
- **v7.2.2 (March 2025)** and **v7.2.1 (April 2023)**: the older industry series. Their overview pages say each was customised from a named release (an earlier release of the same industry framework, or cross-industry v7.0.5 or v7.2.1) and developed with IBM, Microsoft, KPMG or APQC as listed. The contributor and alignment columns were read by hand from those overview pages.
- **Telecommunications v5.0.2** is a much older edition (the PDF's own date is November 2008; the file name carries 2025). It has no operating/support split and a Telecom-specific category 13.0 *Manage and Plan Network*. Its text had broken "fi/fl" ligatures ("Defi ne", "fi nancial"); the loader repaired 216 of them, and each repaired element carries a flag with the printed wording.
- **NACE Corrosion v1.1.1 (December 2018)** is a different kind of document: a PCF edition *with definitions* (see `definitions-and-nace.md`).

## 2. How the industry editions differ from cross-industry
Compared with cross-industry v8.0, joined on the 5-digit ID (`pcf.py compare-all`; `delta <framework>` lists the actual elements):

| Framework | Edition | Shared IDs | % of base | Added IDs | Elements with no ID | Base IDs dropped | Renamed | Comparable? |
|---|---|---|---|---|---|---|---|---|
| `utilities` | v8.0 | 2,005 | 99.6 | 139 | 0 | 9 | 7 | yes |
| `banking` | v8.0 | 2,013 | 100.0 | 126 | 0 | 1 | 8 | yes |
| `consumer-electronics` | v8.0 | 2,013 | 100.0 | 34 | 0 | 1 | 7 | yes |
| `consumer-products` | v8.0 | 2,013 | 100.0 | 26 | 0 | 1 | 9 | yes |
| `telecom` | v5.0.2 | 761 | 37.8 | 881 | 1 | 1253 | 173 | no: version drift v5.0.2 vs v8.0 |
| `aerospace-defense` | v7.2.2 | 1,800 | 89.4 | 516 | 0 | 214 | 101 | no: version drift v7.2.2 vs v8.0 |
| `automotive` | v7.2.2 | 1,672 | 83.0 | 498 | 0 | 342 | 95 | no: version drift v7.2.2 vs v8.0 |
| `education` | v7.2.1 | 1,029 | 51.1 | 441 | 0 | 985 | 226 | no: version drift v7.2.1 vs v8.0 |
| `health-insurance-payor` | v7.2.1 | 1,798 | 89.3 | 343 | 0 | 216 | 96 | no: version drift v7.2.1 vs v8.0 |
| `property-casualty-insurance` | v7.2.2 | 1,689 | 83.9 | 307 | 0 | 325 | 111 | no: version drift v7.2.2 vs v8.0 |
| `broadcasting` | v7.2.2 | 1,710 | 84.9 | 306 | 0 | 304 | 96 | no: version drift v7.2.2 vs v8.0 |
| `city-government` | v7.2.1 | 1,794 | 89.1 | 306 | 0 | 220 | 235 | no: version drift v7.2.1 vs v8.0 |
| `retail` | v7.2.1 | 1,398 | 69.4 | 303 | 0 | 616 | 110 | no: version drift v7.2.1 vs v8.0 |
| `airline` | v7.2.2 | 1,808 | 89.8 | 247 | 0 | 206 | 101 | no: version drift v7.2.2 vs v8.0 |
| `upstream-petroleum` | v7.2.2 | 1,572 | 78.1 | 233 | 1 | 442 | 111 | no: version drift v7.2.2 vs v8.0 |
| `downstream-petroleum` | v7.2.2 | 1,798 | 89.3 | 206 | 0 | 216 | 97 | no: version drift v7.2.2 vs v8.0 |
| `healthcare-provider` | v7.2.1 | 1,793 | 89.0 | 192 | 0 | 221 | 175 | no: version drift v7.2.1 vs v8.0 |
| `life-sciences` | v7.2.2 | 1,792 | 89.0 | 152 | 0 | 222 | 97 | no: version drift v7.2.2 vs v8.0 |
| `corrosion-nace` | v1.1.1 | 1,795 | 89.1 | 52 | 2 | 219 | 95 | no: version drift v1.1.1 vs v8.0 |

What the set shows (evidence, not APQC rules):
1. **Same skeleton.** 20 of the 21 frameworks have 13 categories. Education has 12: its operating group is 1.0 to 6.0 with Human Capital as 6.0, followed by IT, Finance, Assets, Risk, External Relationships and District Capabilities as 7.0 to 12.0, all with education-specific titles.
2. **The v8.0 industry editions are supersets.** Banking, Consumer Products and Consumer Electronics keep all but one cross-industry ID; Utilities keeps all but nine. They add 26 to 139 elements and rename 7 to 9. They do **not** rename any category: the additions sit inside the standard categories (for Banking and Utilities mostly in 5.0 Deliver Services; for the consumer editions in 2.0 and 3.0).
3. **Additions are specific, not generic.** For example, Utilities adds a regulated-tariff group (2.4, rate cases and tariff filings), commodity trading (3.6) and network operation and metering under 5.0; see `pcf.py delta utilities --level 2,3`.
4. **How the older 7.x editions rename categories.** Against v8.0 many differ at categories 4, 5 and 7, but that is mostly version drift (v8.0 renamed 4.0 "Deliver Physical Products" to "Manage Supply Chain for Physical Products", and 7.0 "Human Capital" to "Human Resources"). NACE carries the cross-industry v7.2.1 category names, so it is the baseline for the 7.x editions. Against it there are three patterns:
   - *No real renames* (only "Deliver Service" for "Deliver Services"): Health Insurance Payor, Life Sciences, Broadcasting, Aerospace and Defense, Petroleum Downstream.
   - *One to three operating categories renamed*: Airline (5.0 *Deliver Airline Services*), Property and Casualty (4.0 *Deliver Products and Services*), Automotive (2.0 *Develop New Vehicles*, 4.0 *Build Vehicle and logistics*), Petroleum Upstream (2.0 to 4.0, built around technologies, exploration and appraisal, and production).
   - *Most operating categories re-cut*: Retail (2.0 to 6.0), Healthcare Provider (2.0 to 5.0), City Government (2.0 to 6.0), Education (and 12 categories, above).
   Their lower overlap with v8.0 (51% to 90%) mixes this with ordinary version drift, so those percentages are *not* a clean measure of industry difference.
5. **Support categories (7 to 13) are mostly stable** across industries; where industries change them, it is by adding elements (for example regulatory and risk content in Banking's category 11).
6. **Some industry-specific additions have no APQC ID**: Telecom 1, Upstream 1 and NACE 2 elements are printed without a 5-digit ID. IDs are not issued for every industry addition, which is why local elements in a derived framework can legitimately lack APQC IDs (`building-frameworks.md`).
7. **Depth varies**: Property and Casualty and Health Insurance Payor go to six levels; Telecom stops at four.
8. **How they were made** (from the overview pages): a named base release, customised by an industry or consulting partner plus APQC subject-matter expertise, with feedback from practitioners. A new framework follows the same pattern: choose a base, add the industry's own processes, record who contributed and what the base was.

## 3. The operating categories, framework by framework
Read each 7.x row against the `cross-industry` row with that in mind: differences at 4, 5 and 7 are largely v8.0 renaming (section 2, point 4).

| Framework | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| `cross-industry` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Manage Supply Chain for Physical Products | Deliver Services | Manage Customer Service |
| `banking` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Manage Supply Chain for Physical Products | Deliver Services | Manage Customer Service |
| `consumer-electronics` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Manage Supply Chain for Physical Products | Deliver Services | Manage Customer Service |
| `consumer-products` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Manage Supply Chain for Physical Products | Deliver Services | Manage Customer Service |
| `utilities` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Manage Supply Chain for Physical Products | Deliver Services | Manage Customer Service |
| `aerospace-defense` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Deliver Physical Products | Deliver Service | Manage Customer Service |
| `airline` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Deliver Physical Products | Deliver Airline Services | Manage Customer Service |
| `automotive` | Develop Vision and Strategy | Develop New Vehicles | Market and Sell Products and Services | Build Vehicle and logistics | Deliver Service | Manage Customer Service |
| `broadcasting` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Deliver Physical Products | Deliver Service | Manage Customer Service |
| `life-sciences` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Deliver Physical Products | Deliver Service | Manage Customer Service |
| `downstream-petroleum` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Deliver Physical Products | Deliver Service | Manage Customer Service |
| `upstream-petroleum` | Develop Vision and Strategy | Develop and Manage Upstream Petroleum-Related Technologies | Acquire, Explore, and Appraise Hydrocarbon Assets | Develop, Produce, and Deplete Hydrocarbon Assets | Deliver Services | Manage Customer Service |
| `property-casualty-insurance` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Deliver Products and Services | Deliver Service | Manage Customer Service |
| `city-government` | Develop Vision and Strategy | Develop and Manage City Services | Promote the City | Deliver City Products | Deliver Service | Engage Constituents |
| `education` | Develop Vision and Strategy | Develop, Deliver, and Assess Curriculum, Assessment, and Instruction | Design and Deliver Student Support Services | Design and Manage Operations | Manage Student and Stakeholder Relationship and Engagement | Develop and Manage Human Capital |
| `health-insurance-payor` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Deliver Physical Products | Deliver Service | Manage Customer Service |
| `healthcare-provider` | Develop Vision and Strategy | Develop and Manage Health Care Services | Market Health Care Services | Deliver Health Care Services | Deliver Service | Manage Customer Service |
| `retail` | Develop Vision and Strategy | Develop and Manage Customer Experience | Market Products and Services | Merchandise Products and Services | Deliver Products | Deliver Services |
| `telecom` | Develop Vision and Strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Deliver Products and Services | Manage Customer Service | Develop and Manage Human Capital |
| `corrosion-nace` | Develop vision and strategy | Develop and Manage Products and Services | Market and Sell Products and Services | Deliver Physical Products | Deliver Services | Manage Customer Service |

## 4. Choosing a base framework
1. Describe the business in plain words and run `python <skill-dir>/scripts/pcf.py bases "<description>"`. It ranks the loaded frameworks by how distinctive their industry-only elements match your words. It reports *Clear leader*, *Ambiguous* or *Weak match*; keywords cannot tell, for example, a retail bank from a retail store, so treat the output as a short list.
2. Read the top candidates: `pcf.py --framework <name> tree 1.0 --depth 1` (category and group names) and `pcf.py delta <name> --level 2,3` (what it adds to cross-industry).
3. Prefer a **v8.0** edition when two candidates are close: they keep all cross-industry IDs and are current. An older edition may be the only one for the sector (for example Airline, Upstream, Healthcare Provider); then check which of its elements have moved or vanished in v8.0 (`pcf.py diff`).
4. If nothing fits, **start from cross-industry** and add the sector's processes as local elements. This is normal: APQC's own coverage is a finite list of sectors.
5. Say which base you chose and why, in the framework's `status_note` and in the client deliverable.
6. For a client whose business spans sectors (for example a bank with a retail arm), you may use one base and **graft** the other sector's relevant groups (`building-frameworks.md`), or keep two frameworks and map between them by ID.

## 5. Versions, numbering and comparing across editions
- Numbers are edition-specific. The same activity can sit at different numbers in different frameworks (Education puts finance at 8.0; cross-industry v8.0 at 9.0; Telecom at 8.0, with its own groups beneath). **Always tag with the edition**: `APQC PCF Banking v8.0 9.2.4 [10745] Manage and process collections`. `pcf.py show` prints the tag to use; `pcf.py validate` checks each tag against the framework its label names.
- IDs are the better join key across editions and frameworks, but an ID is not proof of identical meaning: see `osb-glossary.md` section 4 (two IDs changed meaning between v6.0 and v8.0). After joining on ID, compare the names.
- A 7.x industry edition and the v8.0 cross-industry edition differ both because of the industry and because of the version. For a clean industry-versus-generic comparison use the v8.0 industry editions.
- **Pearson (2014) used the education PCF**; the loaded Education v7.2.1 shows the same shape its case study describes (finance at 8.0; category 2.0 *Develop, Deliver, and Assess Curriculum, Assessment, and Instruction*; 4.0 *Design and Manage Operations*). Atmos Energy used a utilities PCF in 2021 (an earlier edition than the v8.0 one loaded here).

## 6. What the loaded frameworks do not contain
- **No definitions** except in NACE Corrosion, and no APQC measures. `pcf.py show` offers an ID-matched definition from the NACE edition for elements it covers (about 80% of cross-industry IDs), clearly labelled.
- **No geography-specific framework.** None of the 19 PDFs is a country or region edition; jurisdiction-specific obligations (a licence regime, a tax regime, a data-protection law) are not in any of them. Adapting to a geography is therefore a modelling task: add them as local elements with a citation (`building-frameworks.md`, geography overlays).
- **No other sectors.** APQC may publish other industry editions or newer ones (the loaded v7.x editions are older than v8.0); check apqc.org when a client's sector is missing or an edition looks old, and ingest the PDF when you have it.

## 7. Loading another PDF
```bash
python <skill-dir>/scripts/ingest_pcf_pdf.py <file.pdf> --id apqc-pcf-<slug> --industry "<Industry>" --kind industry --name "<display name>" \
    --out <data folder> --register --compare <existing.json>     # then read the report
python <skill-dir>/scripts/ingest_pcf_definitions.py <file.pdf> --id ... --first-page N --last-page M      # editions with definitions (single column)
```
- It reads each page's columns from word positions, rebuilds entries, and **reconciles every ID in the raw text against the IDs parsed** (as multisets). It reproduces the cross-industry v8.0 dataset exactly (the regression test).
- **It never drops an element silently.** Two different elements printed with the same number are a *collision* and stop the load until you decide, with an explicit `--fix <printed number>:<ID>=<correct number>` (recorded on the node). The same option corrects a plain number typo (`--fix 9.87.5.5=9.8.5.5`). Read the document order to decide; never "correct" toward another edition's numbering without evidence.
- Numbering gaps are warnings (industry editions have real ones); orphans and ID mismatches are errors.
- Set `--operating N` when an edition has a different number of operating categories, or `operating_categories: null` in the dataset when it states none.
- Record what you changed in `source-quirks.md` section 9.
