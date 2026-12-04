# Building a new PCF-based framework: a new industry, sector or geography

Use this when no loaded framework fits (a new sector, a niche, a country or region, or a client's own variant) and the user wants a framework in the same shape: numbered, levelled, with stable IDs, comparable with APQC's. The method follows what the 19 loaded APQC industry editions show (`industry-frameworks.md`): choose a base, keep its skeleton, add the sector's own processes inside it, record who contributed and what the base was. The tool is `pcf.py build`; this file is the method and the judgement calls around it.

Sections marked **Guidance** are this skill's practice, not APQC rules.

## Contents
1. What a derived framework is (and is not)
2. The method, step by step
3. The build spec and its operations
4. Identifiers, numbering and naming
5. Geography: overlays on a base
6. Quality gates before anyone uses it
7. Versioning, rebasing and governance
8. Licence, attribution and the derivative notice
9. Worked example (illustrative)
10. Limits

## 1. What a derived framework is (and is not)
- **Is:** a taxonomy dataset (same schema as the shipped ones) built from a base framework by recorded operations. It carries its base's identity and hash, a full change log, local IDs for added elements, and a derivative notice. Every command works on it: `show`, `tree`, `search`, `export`, `landscape`, `sipoc`, `validate`, `rollup`, `diff`, `check`.
- **Is not:** an APQC publication, an endorsed variant, or a process model. It names and places processes; it does not sequence them (BPMN does that).
- **Never** carries APQC-issued 5-digit IDs for elements APQC did not issue. Local elements get `LOC-<PREFIX>-nnnn`.
- Derived frameworks are written to a folder you own (`./pcf_custom` by default, or `$PCF_CUSTOM_DIR`), not into the skill, and are found automatically by `--framework <id>`.

## 2. The method, step by step
1. **Define the scope in one paragraph:** the sector, the business model, the geography, who will use the framework and for what (landscape, process register, benchmarking, BPMN programme). Frameworks built "for everything" never get used.
2. **Pick the base** (`industry-frameworks.md` section 4): `pcf.py bases "<description>"`, then read the candidates' Level 2 groups and `delta`. Prefer a v8.0 edition; otherwise cross-industry. Write down why.
3. **Collect evidence of what the sector does that the base lacks.** Sources, in order of value: the client's own process inventory or SOPs; regulatory and licence obligations (cite them); industry body documents; interview notes; adjacent APQC frameworks (graft candidates: `pcf.py delta <other>`; `search` across them).
4. **Test coverage before adding anything:** classify each item of evidence against the base first (`classification-method.md`). Only what has no honest home becomes a local element. Most sector language is wording, not a new process; use `rename`, not `add`, for that.
5. **Write the spec** (section 3): `pcf.py scaffold` gives a template; keep one operation per decision, each with a reason or justification.
6. **Build and check:** `pcf.py build spec.json`, then `pcf.py check <id>` and `pcf.py diff <base> <id>` (the diff should show exactly what you meant, nothing else).
7. **Review with the people who run the sector** in a workshop (APQC's Concentra case study used a seven-step loop: draft from a standard, assign stakeholders, review internally, communicate, review with stakeholders, iterate, sign off; see `case-studies.md`). Adjust the spec, not the output file.
8. **Pilot on real work:** classify 20 to 30 of the client's processes into it; log every one that does not fit. Fix the spec, rebuild. Repeat until misfits are rare.
9. **Publish internally** with the derivative notice, a version, an owner and a review date. Tag every deliverable with the derived tag (`pcf.py show` prints it).
10. **Offer feedback upstream** if you found a real gap in APQC's frameworks: the PCF PDF invites comments at pcf_feedback@apqc.org. APQC may or may not adopt it; the local element stays valid either way.

## 3. The build spec and its operations
A JSON file; `pcf.py scaffold [--base b] [--industry i] [--geography g] -o spec.json` writes a template. Placeholders (`<...>`, TODO, TBD) are refused by `build`.

```json
{ "id": "my-sector-uk", "name": "My Sector PCF (UK)", "version": "0.1",
  "base": "utilities@8.0", "industry": "My sector", "geography": "UK", "owner": "Team name",
  "status_note": "draft for workshop", "operations": [ ... ] }
```
`base` may be any loaded framework (`name`, `name@version`) **including another derived framework**, so a sector framework can be built once and specialised per country.

| Operation | Fields | What it does |
|---|---|---|
| `exclude` | `ref`, `reason` | Remove an element and everything below it |
| `rename` | `ref`, `name`, `reason` | Local wording; the base name is kept (`base_name`) and the node is flagged |
| `define` | `ref`, `definition`, `source` | Attach a definition (marked as local) |
| `tag` | `ref`, `tags` | Add tags (for example `UK-overlay`, `regulated`) |
| `add` | `parent` (a ref, `@alias` or `root`), `name`, `definition`, `justification`, `after`, `key`, `geography` | New local element; `root` adds a new Level 1 category; `key` lets later operations say `@key` |
| `move` | `ref`, `to`, `after` | Re-parent a subtree |
| `graft` | `from` (framework), `ref`, `under`, `after`, `depth`, `with_children` | Copy an element (and, optionally, descendants to `depth`) from another loaded framework, keeping its APQC IDs; elements whose ID is already present are skipped |

**`ref` can be a base number (`9.2.4`), a 5-digit or local ID (`10745`, `LOC-X-0003`) or an `@alias`.** Prefer **IDs**: numbers are edition-specific and shift when the base is updated; IDs survive (check names after a rebase). The tool tells you plainly when a ref does not resolve.

Operations apply in order against the framework being built; refs always mean the **base's** numbering (renumbering happens at the end).

## 4. Identifiers, numbering and naming
- **IDs.** APQC elements keep their 5-digit IDs (including grafted ones). Local elements get `LOC-<PREFIX>-nnnn`; the prefix comes from the spec `id` (or `id_prefix`); numbering continues after any inherited local IDs, so a rebuild never reuses one. The checker errors on a local element with a 5-digit ID or a repeated local ID.
- **Numbers.** The result is renumbered in document order (categories `1.0`, `2.0`, ...; children `parent.1`, `parent.2`...). Each element keeps `base_num` (its number in the base) and `base_framework`, so a mapping back is always possible. **Numbers therefore change when you add or exclude**; deliverables must carry the derived framework's tag and version.
- **Naming rules** (**Guidance**; PCF's own style plus the Concentra rules in `case-studies.md`): verb-noun names ("Manage vessel and crew transfer operations", not "Vessel management"); concise, understandable without reading the parent; mutually exclusive siblings (the checker warns on repeated sibling names); fewer than about 15 children per parent (more usually hides a missing level); depth only as far as the evidence supports (APQC editions run from four to six levels, and 114 of 362 cross-industry processes have no children); local wording only where it helps the user, otherwise keep APQC's.
- **Do not** put client names, system names or org units in element names; those belong in the register beside the element.

## 5. Geography: overlays on a base
None of the 19 loaded editions is a country or region edition, so jurisdiction content is not in any of them; it is **added, with citations**. **Guidance:**
1. **Keep the global skeleton and overlay the local.** A jurisdiction changes *obligations and reporting*, rarely the way a business creates value. Most overlay elements attach under compliance, reporting, tax, labour, data and environment processes.
2. **Anchor points** (all present in cross-industry v8.0; confirm with `pcf.py show`). `pcf.py scaffold --geography <name>` emits one placeholder `add` per anchor to fill in or delete:

   | Concern | Anchor |
   |---|---|
   | Regulatory compliance | 11.2.2 Manage regulatory compliance; 11.2.1 Establish compliance framework and policies |
   | Statutory and regulatory reporting | 9.3.4.6 Produce quarterly/annual filings and shareholder reports; 9.3.4.7 Produce regulatory reports |
   | Tax | 9.9.2 Process taxes; 9.5.3 Manage and process payroll taxes |
   | Employment and labour law | 7.4 Manage employee relations; 7.4.5 Monitor legal and regulatory environment |
   | Data protection and IT regulation | 8.3.5 Develop and manage IT security, privacy, and data protection; 8.3.1.1 Determine and evaluate IT regulatory and audit requirements |
   | Environment, health and safety, sustainability reporting | 13.9 Manage environmental health and safety (EHS); 13.10.2.3 Perform sustainability reporting |
   | Trade and customs | 9.11 Perform global trade services |
   | Government, industry bodies, legal | 12.2.1 Manage government relations; 12.2.3 Manage relations with trade or industry groups; 12.4 Manage legal and ethical issues |
   | Product regulation | 2.1.3.5 Manage regulatory requirements; 6.4.4 Submit regulatory reports |
   | Internal control reporting | 9.8.3 Report on internal controls compliance |
3. **Every overlay element needs a citation** in `justification` (the law, licence condition, regulator guidance or client document). Do not write law from memory; if you cannot cite it, mark the element as an open question and leave it out of the build. Set `geography` on the element and `tag` the anchor.
4. **Many jurisdictions:** build the sector framework once; derive one framework per jurisdiction from it (`base` = the sector framework). Compare variants with `pcf.py diff`.
5. **Regulated pricing, licences, markets** are sector-and-jurisdiction specific; look at the loaded Utilities, Banking and Telecom editions for how APQC's contributors modelled regulation (for example Utilities 2.4 on tariffs and rate filings; Telecom's licence and spectrum elements under 13.2.2).

## 6. Quality gates before anyone uses it
| Gate | How |
|---|---|
| Integrity | `pcf.py check <id>`: no orphans, no placeholders, local IDs valid and unique; warnings read and either fixed or accepted |
| Intent | `pcf.py diff <base> <id>` shows only the changes you meant; `delta`-style review of every `add` |
| Fit | classify a sample of the client's real processes; track misfits; rebuild |
| Coverage | `pcf.py rollup map.csv --level 2` on the client's process inventory: unmapped items and empty groups both teach something |
| Readability | `pcf.py landscape --png`; show it to someone from the sector |
| Review | workshop sign-off by sector people; record names and date in `status_note` |
| Traceability | every `add` has a `justification`; every `exclude` and `rename` has a `reason` (the build log keeps them) |

## 7. Versioning, rebasing and governance
- Versions `0.x` are drafts; `1.0` is signed off. Record owner and review date; **review on a schedule** (the Concentra case study reviews its taxonomy every six months).
- Keep the **spec in version control**; the built dataset is reproducible from it and records the base's SHA-256.
- **Rebasing onto a newer APQC edition:** change `base`, rebuild, run `pcf.py diff <old> <new>`, then read every operation: refs by number may now point elsewhere, refs by ID may point at a renamed element. Re-check the names the way `osb-glossary.md` section 4 describes.
- **Process ownership:** the framework needs an owner with authority to approve changes (Atmos Energy's process-owner model, `case-studies.md`). One name, one forum, one change log.
- Never edit the built JSON by hand; change the spec and rebuild.

## 8. Licence, attribution and the derivative notice
The PCF PDFs grant a perpetual, worldwide, royalty-free licence to use, copy, publish, modify and create derivative works, **provided every copy and derivative carries APQC's attribution text** (the NACE edition words it as "a copy of this notice"). The built dataset therefore embeds the attribution, the base's licence text and a derivative notice that says the changes are local and have not been reviewed or endorsed by APQC. Carry all of it into deliverables (`export` and `landscape` already do). Elements marked `LOC-` are yours; do not present them as APQC's.

## 9. Worked examples
**An example derived build: an IT services and consulting framework.** Cross-industry v8.0 serves as the base; operations exclude physical-product elements, rename product-centric categories, add local elements for consulting and platform delivery, and graft APQC's workforce-scheduling element, with each local element tagged with its evidence level. Keeping the build spec reproducible means rebuilding it reproduces the framework exactly, which is the test of a build you can trust. A Maturity Explorer page can then be generated from it (`maturity-explorer.md`).

**An illustrative build** (below) exercised the tool on a different case.

A test build derived a "UK offshore wind operator" framework from Utilities v8.0 to exercise the tool (the content is illustrative, not authoritative, and carries no legal citations). Operations: `exclude` the regulated-tariff group (2.4) and the metering elements; `rename` 5.4.3 to local wording; `define` one element; `add` a new Level 1 category "Develop and Operate Offshore Generation Assets" with two local elements; `graft` an asset-exit group from Upstream Petroleum (which shows why `depth` and review matter: it arrived with well-abandonment detail that does not suit wind); `add` two UK compliance elements under 11.2.2 and `tag` the anchor. Result: 2,121 elements and 14 categories, 38 elements excluded, 5 local IDs minted, the base untouched, and a variant for another jurisdiction built on top in one further small spec. Run `pcf.py scaffold` to start your own.

## 10. Limits
- The tool checks **structure and hygiene**, not whether the framework is right. MECE-ness, completeness and usefulness are judged in the review and pilot.
- It carries APQC's names and IDs, and definitions only where the source had them (`definitions-and-nace.md`); it does not write definitions for local elements: provide them in `define` or leave them empty.
- It does not model measures or benchmarks.
- A derived framework is not comparable with APQC's benchmarking data for the base: APQC's benchmarks attach to APQC's elements and measures, not to yours.
