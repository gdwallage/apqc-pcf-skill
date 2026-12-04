# Definitions: the NACE Corrosion edition, and how to use it

Source: **K07890**, *NACE Corrosion Process Classification Framework*, Version 1.1.1, December 2018 (298 pages; file dated April 2023). The only loaded source that carries **definitions** for PCF elements. Loaded as `data/pcf_corrosion_nace_v1.1.1.json` (`--framework corrosion`).

## Contents
1. What the document is
2. What was extracted, and how
3. Using the definitions for any framework
4. Cautions
5. KPIs and "process insight"
6. Licence

## 1. What the document is
A PCF edition for corrosion management, built (per its own front matter) from cross-industry PCF v7.2.1, with APQC definitions for each element, **corrosion-specific guidance** added under many elements, and a closing section ("Process elements dimensions at a glance", pages 260 to 298) that repeats only the corrosion-specific text by category. It also shows how an industry edition is authored: it adds elements APQC did not number, adds guidance, and keeps the base skeleton.

## 2. What was extracted, and how
`scripts/ingest_pcf_definitions.py` (pages 4 to 259, the definitions section):
- **1,857 elements** (13 categories, 72 groups, 328 processes, 1,265 activities, 179 tasks), every ID reconciled against the raw text.
- **1,660 elements have a definition**: the first indent level under the heading (set in the document's heading font).
- **207 elements carry industry notes**: paragraphs indented further (about 35pt deeper) are stored separately as `industry_notes`. Example: for "Identify competitors" the generic definition is APQC-style; the note adds corrosion-specific competitor context. Counts by category: 10 Assets (39), 2 Products (32), 13 Capabilities (31), 7 Human capital (25), 11 and 12 (19 each).
- **2 elements have no APQC ID** and are real additions: 1.1.1.10 *Identify external safety concerns* and 1.1.1.11 *Indentify reputation perception* (the typo is the source's; the dataset keeps it).
- **Flags in the data:** one numbering typo corrected explicitly (3.2.2.4 printed twice; the second is 3.3.2.4, ID 17683); 8 elements on page 104 come from a damaged text layer and were rebuilt from the content stream, so their industry notes are not separated; IDs printed with broken brackets ("(20846", "(16404 )") were read correctly.

## 3. Using the definitions for any framework
- `pcf.py --framework corrosion show <ref>` prints the definition and industry notes.
- For **any other framework**, `pcf.py show` adds an **ID-matched definition from this edition** when the element has none of its own. About 80% of cross-industry IDs (1,610 of 2,014) are covered. The output says it came from the NACE edition and was matched on ID.
- When you describe an element to a client, say "per the NACE edition's definition (v7.2.1-era APQC wording)" and keep it to a sentence or two; do not present it as the current APQC definition (APQC's current definitions are in its separate definitions and key-measures collection, which is not loaded).
- For a **derived framework**, add definitions with `define`; the loader does not invent them.

## 4. Cautions
- **Era and drift.** The wording is from the v7.2.1 era. An ID can keep its number-independent identity while its wording or scope moves (`osb-glossary.md` section 4). If an element was renamed after v7.2.1, its definition here may describe the old concept; compare names before relying on it.
- **Inline industry wording.** The first paragraph is the generic definition, but a few contain corrosion-specific phrasing inline (for example, a parenthesis about military and fuel-supply customers under 3.5.3). The indent test cannot separate those.
- **Some definitions read oddly** because they are what the source says: for example, "Manage and process collections" (9.2.4) is defined there in terms of posting entries to accounts and preparing receivables. Quote what the source says, and do not "improve" it.
- **Typos in the source** (for example "stuffiest" for "sufficient" in one note, "Indentify") are kept as printed.

## 5. KPIs and "process insight"
Each category page lists "Key Performance Indicators". **In this edition every one of the 13 categories lists the same two measures, *Gross revenue* and *Net income*, followed by the same process-insight sentence** (they can be viewed per FTE or in year-over-year growth). They are stored (`meta.category_info`), but do **not** present them as category-specific or corrosion-specific measures; they are generic placeholders in this version.

## 6. Licence
The NACE edition's copyright page (©2022 APQC) grants a perpetual, worldwide, royalty-free licence to use, copy, publish, modify and create derivative works of the PCF, provided all copies and derivative works contain a copy of the notice. The dataset stores that text (assembled from the two-column page). Carry the notice with anything that reproduces its content. NACE International is named on the page as the corrosion body behind the edition.
