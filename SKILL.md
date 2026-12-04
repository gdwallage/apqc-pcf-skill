---
name: "apqc-pcf"
description: Expert on the APQC Process Classification Framework (PCF), the five-level process taxonomy (Category to Task; numbers like 9.2.2 plus 5-digit IDs). Explains it, classifies processes against it, decomposes domains, builds registers, landscapes, SIPOCs and a hyperlinked maturity explorer, validates references, and BUILDS NEW FRAMEWORKS for new industries, sectors or geographies. Loaded with cross-industry v8.0, 18 industry editions, NACE definitions, Seven Tenets, OSB glossary and case studies. Asks which industry applies when unclear. Use whenever the user mentions APQC, PCF, process classification, taxonomy, hierarchy or numbering, L1/L2/L3, process landscape, register, SIPOC, maturity assessment, an industry or geography variant, creating a process framework, or asks "where does this process sit". Also use at the START of any process discovery, mapping, BPMN or operating-model work (alongside the bpmn skill), even if APQC is never named.
---

# APQC PCF skill

Gives Claude working command of the APQC Process Classification Framework: what it is, how it is numbered, where every element sits, and how to use it to jump-start process work. The framework data is cached in `data/` and read by `scripts/pcf.py`, so numbers, IDs and names come from the source document, never from memory.

**Loaded now (20 frameworks, `pcf.py info`):** Cross-Industry v8.0 plus 18 APQC industry editions (v8.0: Utilities, Banking, Consumer Products, Consumer Electronics; v7.2.2: Upstream and Downstream Petroleum, Property and Casualty Insurance, Life Sciences, Broadcasting, Automotive, Airline, Aerospace and Defense; v7.2.1: Retail, Health Insurance Payor, Healthcare Provider, Education, City Government; Telecommunications v5.0.2) and the NACE Corrosion edition, which carries definitions. Also a practice layer (APQC's Seven Tenets; the April 2026 PPM overview; the 2026 Playbook), the OSB glossary (973 terms), a SIPOC template, and four APQC adoption documents. **Not loaded:** APQC's current element definitions and measures, any geography-specific edition, member-only content. A framework you build is kept in your own folder and found automatically.

`<skill-dir>` below means the folder containing this file. Commands are written as `python <skill-dir>/scripts/pcf.py ...`; use `python3` where `python` is Python 2 or absent. See "Portability" below for what this skill assumes of the platform running it.

## What is in the box
| File | Use it for |
|---|---|
| `README.md` | The human guide: what the skill can and cannot do, how to use it, commands, portability, maintenance |
| `AGENTS.md` | Short pointer for harnesses that read an instructions file instead of loading skills |
| `scripts/pcf.py` | Lookup, search, tree, validate, rollup, export, landscape, diff, compare, bases, build (see Commands) |
| `scripts/ingest_pcf_pdf.py`, `scripts/ingest_pcf_definitions.py` | Load another PCF PDF (hierarchy edition, or an edition with definitions) with ID reconciliation and explicit typo fixes |
| `data/pcf_*.json` (20 files) | One dataset per framework: number, ID, name, level, parent, flags (and definitions in NACE) |
| `data/frameworks.json`, `data/config.json` | Registry of loaded datasets; framework-selection settings (ask which industry applies, default framework, suggestions) |
| `scripts/build_explorer.py`, `assets/maturity_explorer_template.html`, `scripts/smoke_test_explorer.py` | Build a hyperlinked Maturity Explorer page for any framework; browser smoke test |
| `references/pcf-fundamentals.md` | Levels, numbering, licence and attribution text, what the PDF lacks |
| `references/cross-industry-v8-map.md` | Level 1 and 2 map with counts and orientation |
| `references/classification-method.md` | The classification procedure, boundary rules, end-to-end flow maps, record template |
| `references/bpmn-integration.md` | Level mapping to BPMN, tag format, sidecar, workflow, roll-up |
| `references/source-quirks.md` | Duplicate IDs, typos and other oddities in v8.0 and in the industry editions, and every correction applied |
| `references/industry-frameworks.md` | What is loaded, how industry editions differ (with tables), choosing a base, numbering across editions, loading another PDF |
| `references/building-frameworks.md` | Building a new framework for a new industry, sector or geography: method, spec operations, IDs, geography overlays, quality gates, licence |
| `references/maturity-explorer.md` | The Maturity Explorer: build and publish, features, roll-up rules, where ratings are kept, customising, testing, cautions |
| `references/it-services-resourcing.md` | Study of how consulting and IT services firms manage skills, availability, allocation, bench and utilisation, and how to model it (with evidence limits) |
| `references/definitions-and-nace.md` | The NACE edition: definitions, industry notes, how to use them for any framework, cautions |
| `references/process-management-practice.md` | Seven Tenets aligned to PCF 13.1/13.4, 2026 survey findings (with limits), APQC resources |
| `data/seven_tenets_alignment.json` | Tenet activities mapped to PCF nodes (read through `pcf.py tenets`) |
| `references/osb-glossary.md` | OSB glossary: scope, the 24 PCF links crosswalked v6.0 to v8.0, what that teaches about IDs, licence |
| `data/osb_glossary_2024.json` | 973 glossary terms with definitions (read through `pcf.py gloss`) |
| `references/case-studies.md` | Pearson, Atmos Energy and Concentra case studies, the 2026 "work is lost between teams" article (with figures and a sponsor caveat), patterns and cautions |
| `references/sipoc.md` | SIPOC method (10 steps), template details, mapping to PCF levels and to BPMN, workflow and quality rules |

Read only what the task needs. For a plain "explain the PCF" question, this file plus `pcf-fundamentals.md` is enough. For classification, read `classification-method.md`. Before the first script run in a session, check `python <skill-dir>/scripts/pcf.py info`; openpyxl and cairosvg are needed only for `export --format xlsx` and `landscape --png` (`pip install openpyxl cairosvg`, adding `--break-system-packages` only where the platform's Python is externally managed).

## Portability
This skill is a plain folder: `SKILL.md` (YAML frontmatter with `name` and `description`, then instructions), `scripts/`, `data/`, `references/`, `assets/`. It follows the open Agent Skills layout, so any harness that can load such a folder, or that lets you paste `SKILL.md` into its instructions and run shell commands, can use it. Nothing in it calls a vendor API.

**What it needs from the platform**
- Python 3.8 or later and the ability to run a shell command. The core scripts use the standard library only.
- Read access to this folder. The data is read in place; nothing is written into it. Settings and any framework you build go to `./pcf_custom/` in the working directory, or to `$PCF_CUSTOM_DIR` (set it when the working directory changes between runs, or when the skill folder is read-only).
- Optional: `openpyxl` (Excel export), `cairosvg` (PNG landscapes), `playwright` (explorer smoke test), a browser to open the explorer, a web search tool (recency check only).

**Wording in this file that names a capability, not a product.** "Ask the user" means any question mechanism the platform has, else plain text. "Hand over a file" means attach, upload or print its path. "Web search" means any search tool, or asking the user for the file. "The `bpmn` skill" is a companion skill; without it, use `references/bpmn-integration.md` and any BPMN modeller or other BPMN capability available.

**If the platform has no shell** (chat only): the skill cannot run `pcf.py`, so it cannot meet rule 1 (data first). Do not answer from memory. Ask the user to run the command and paste the output, or to upload the relevant `data/pcf_*.json` file, and work from that.

**Check once per session:** `python <skill-dir>/scripts/pcf.py info` should list 21 frameworks. If it does not, stop and report the error rather than continuing.

## First, which framework? (ask if it is not known)
Every number, ID and tag belongs to one framework, so settle which before classifying, mapping, registering, drawing or rating:
1. **The user said** (an industry, a framework name, a file or tag that identifies it): use it, and say which.
2. **A default applies** (`pcf.py config` shows it): use the configured default, say so, and offer to switch.
3. **Otherwise ask, once, before doing the work.** Run `pcf.py choose "<what you know about the business>" --json`. If its `verdict` is "clear", offer its options; if "ambiguous" or "weak", ask an open question instead ("which sector's process language does the client use?"). Put the options to the user as choices (a multiple-choice or question tool if the platform has one, otherwise a short numbered list in plain text). "Another industry" means the user names it; then `pcf.py bases "<description>"`, or build one (`building-frameworks.md`).
4. **If the user declines or says "the generic one"**: use cross-industry and state it.
Skip the question when the answer cannot change the result (explaining the PCF in general, a glossary lookup). The setting is optional: `pcf.py config --ask off` stops the question and the stderr reminder; `pcf.py config --set-default <name>` fixes a default; `--suggest a,b` changes what is offered first.

## Decide what is being asked
| The user wants | Mode | Do this |
|---|---|---|
| to understand the PCF, or to explain it to a client | **Explain** | Use "Explaining the PCF" below; offer `landscape` for a picture |
| to place a process, activity, system or team in the PCF | **Classify** | `classification-method.md`; `pcf.py search`, `tree`, `show` |
| the standard breakdown of a domain ("what is in finance revenue accounting?") | **Decompose** | `pcf.py tree <ref> --depth N`; present as an outline with IDs |
| a process register, inventory or scope list for a project | **Register** | `pcf.py export <refs> --register -o register.xlsx` |
| a one-page map of the framework or a category | **Landscape** | `pcf.py landscape --png` or `--cat N --level 3 --png` |
| to model or document a process | **Map to BPMN** | Classify first, then the `bpmn` skill; `bpmn-integration.md` |
| to check references in a model, deck or document | **Validate** | `pcf.py validate <files>` |
| coverage, gaps, heat-map input | **Roll up** | `pcf.py rollup map.csv --level 2 [--scope N]` |
| to rate maturity, aggregate or decompose ratings through the hierarchy, or a hyperlinked product with every item | **Maturity** | `build_explorer.py --framework <name> --org "<Client>"`, then hand over or host the HTML page; `maturity-explorer.md` |
| the client's sector, "which framework should we use", how an industry differs from the generic one | **Industry** | `pcf.py bases "<description>"`, `compare-all`, `delta <name>`; `industry-frameworks.md`; add `--framework <name>` to every command |
| a framework for a sector, niche or country that no loaded edition covers, or a client-specific variant | **Build** | `building-frameworks.md`; `pcf.py scaffold`, `build`, `check`, `diff` |
| to compare versions or frameworks | **Compare** | `pcf.py diff A@ver B@ver`; `compare-all`; `delta` |
| to add a framework PDF | **Load** | `ingest_pcf_pdf.py` / `ingest_pcf_definitions.py`; `industry-frameworks.md` section 7 |
| what an element means (a definition) | **Define** | `pcf.py show <ref>` (ID-matched NACE definition for any framework); `definitions-and-nace.md` |
| the meaning of a benchmarking measure or term ("what does agent occupancy mean"), KPI wording, or an old PCF number from a legacy document | **Glossary** | `pcf.py gloss`; `osb-glossary.md` |
| how other organisations adopted the PCF, workshop design, taxonomy customisation, process-owner models, a client-pitch example, or the "why do we feel slow / hand-offs" argument | **Cases** | `case-studies.md`; then classify, register or SIPOC as needed |
| to scope or kick off a process (boundaries, suppliers, customers, inputs, outputs, KPIs), "SIPOC", or a workshop sheet before BPMN | **SIPOC** | classify to Level 3, then `pcf.py sipoc <ref>`; `sipoc.md` |
| process governance, ownership, maturity, improvement programme design, "why do our process efforts not stick", the Seven Tenets, APQC's 2026 survey | **Practice** | `process-management-practice.md`; `pcf.py tenets`; then classify and map as needed |

Ask a question only when the answer changes the result materially; the one that usually does is which framework (industry) applies, covered next. Otherwise state the assumption and continue.

## Operating rules, and why
1. **Data first.** Every number, ID and name you quote must come from `pcf.py` output. Each framework has around 2,000 elements and many near-duplicate names; recall from memory will be wrong often enough to embarrass the user in front of a client.
2. **Cite precisely, with framework and edition.** `APQC PCF v8.0 9.2.4 [10745] Manage and process collections`, or for another framework `APQC PCF Banking v8.0 9.2.4 [10745] ...` (`pcf.py show` prints the tag). Numbers belong to one framework edition: the same activity sits at different numbers elsewhere. Numbers are version-specific addresses; the 5-digit ID is APQC's key for the concept (a new ID is meant to be issued when a definition substantially changes). Show both. IDs are the best join key but not proof of identical meaning: in the glossary crosswalk 2 of 23 matched IDs changed name materially between v6.0 and v8.0, so compare names after joining.
3. **Attribution is a licence condition.** Any deliverable that reproduces PCF names, numbers or structure carries APQC's attribution text (in `pcf-fundamentals.md` section 5 and each dataset's `meta.attribution`). `export` and `landscape` embed it. Short tags inside BPMN XML are fine if the pack carries the full text.
4. **Definitions exist only for NACE-covered elements, and no measures.** `pcf.py show` can print an ID-matched definition from the NACE edition (v7.2.1-era wording): label it that way. Otherwise describe an element from its name and place in the tree and say so. Never present your reading as "APQC's definition". If the user can supply APQC's definitions/measures file, load it (`industry-frameworks.md` section 5).
5. **Classify at the evidence level.** A one-liner earns a Level 2/3 mapping. Depth is uneven by design (in cross-industry v8.0, 114 of 362 processes are leaves; categories 10 and 12 stop at Level 4; editions range from four to six levels). Never invent a Level 5.
6. **The PCF classifies; it does not sequence.** Children are not ordered steps. Flow comes from evidence (the `bpmn` skill's job), not from numeric order.
7. **Be honest about what validation proves.** `validate` proves a reference exists and is internally consistent with the loaded version. It cannot prove the process belongs there; that is your classification judgement, so state confidence and the alternatives you rejected.
8. **Never allocate 5-digit IDs.** Only APQC issues them. If nothing fits, map to the nearest parent and call any local addition a local extension.
9. **Use the client's hierarchy as master when they have one**; map theirs to the PCF.
10. **Check recency.** The newest editions loaded are v8.0 (February 2026); some industry editions are older (v7.2.x, Telecom 2008). If the user mentions a newer release, or more than 12 months have passed, search the web for the current version (any search tool; if there is none, ask the user), ask for the file, and ingest it, keeping the older version registered.
11. **Keep taxonomy and practice apart, and attribute each.** Say "PCF v8.0 13.1.1.3" for the taxonomy and "APQC's Seven Tenets (Feb 2025)" or "APQC's November 2025 survey" for practice. The tenets' activities match PCF 13.1 and 13.4 names closely, which is why they align, but the tenets add priorities, not nodes.
12. **Quote survey figures as what they are.** APQC's 2026 percentages come from a survey of 156 practitioners, summarised in a marketing-style playbook. Say "in APQC's survey", give the base, never generalise to "organisations worldwide", never add them up or use them as a client benchmark.
13. **Member-only means unseen.** Many APQC resources named in the decks (the definitions and measures collection, end-to-end process maps, toolkits, tools) are titles only here, and mostly member content. Point to them; never describe what they contain. Where APQC has its own end-to-end maps, say this skill's flow table is a starting map, not APQC's.
14. **Glossary is not a PCF dictionary, and not free to republish.** Use `gloss` to explain measure terms and KPI wording; quote short extracts with attribution. Its footer states only "© 2024 APQC" with no derivative-use licence, so check APQC's terms before putting definitions in client deliverables or sharing the skill outside the organisation. Only 24 terms cite PCF nodes (20 are "See PCF..." pointers with no definition), and they use v6.0 numbers.
15. **SIPOC cells come from people, not from the tool.** `pcf.py sipoc` pre-fills only the PCF tag and candidate steps (PCF children, up to 7 per the template's rule, inferred until confirmed). Suppliers, inputs, outputs, customers, requirements and KPIs must be gathered from those who run the process; the template says not to guess requirements. A SIPOC is scoping context, not a process model.
16. **Case studies are patterns, not proof.** Each is one organisation's self-reported story selected by APQC (Concentra's tool is its own product; the Sept 2026 article has a Smartsheet-sponsored section that is not APQC research). Cite as "APQC's Pearson case study (2014)", never as general evidence; do not carry their percentages or counts to a client; quote sparingly (no reuse licence stated).
17. **Choose the framework before classifying, and say which; ask when it is not known** (the section above). Cross-industry unless the client's sector has an edition and the client wants it. `bases` gives a short list, not a verdict ("Ambiguous" and "Weak match" are real answers). Prefer v8.0 editions when two are close; older editions carry version drift.
18. **Never invent APQC IDs, and never lose elements silently.** Local elements get `LOC-...` IDs. When loading a PDF, two different elements with one number stop the load until you decide with an explicit `--fix`; read the document order, and record every correction (`source-quirks.md` section 9).
19. **Build from evidence, with citations.** Every added element needs a justification (a regulation, a client document, an interview); every exclusion or rename a reason. For geography, add jurisdiction-specific obligations as local elements with a citation, and never write law from memory. A derived framework is not APQC's: carry the attribution and the derivative notice, tag deliverables with the derived tag, and do not quote APQC benchmarks against it.
20. **The builder checks structure, not rightness.** MECE-ness, completeness and usefulness are decided in review and a pilot on real processes (`building-frameworks.md` section 6).
21. **Ratings are judgements, roll-ups are arithmetic.** In a Maturity Explorer, record evidence in the note, do not compare scores across clients or with APQC data, replace the default 0 to 5 scale with the client's own when there is one, and check the status line after opening it (`maturity-explorer.md`). Where ratings live in the browser only, tell the user to export CSV to keep them.

## Commands
All commands accept `--framework <name>` before the sub-command: an id, `id@version`, or a unique part of the name or industry (`banking`, `upstream`, `payor`, `corrosion`, or a derived framework's id; default cross-industry). `--version` selects an edition when several are loaded. Derived frameworks are found in `./pcf_custom` or `$PCF_CUSTOM_DIR`.

```bash
python <skill-dir>/scripts/pcf.py choose "IT consultancy and integrator" [--json]           # options to put to the user: which framework applies (clear / ambiguous / weak)
python <skill-dir>/scripts/pcf.py config [--set-default NAME|none] [--ask on|off] [--suggest a,b]   # default framework and the ask-which-industry setting
python <skill-dir>/scripts/pcf.py info                              # all frameworks with sizes, contributors, alignment; selected dataset provenance and hash
python <skill-dir>/scripts/pcf.py show 9.2.4 10743                  # by number or 5-digit ID: breadcrumb, children, flags, tag
python <skill-dir>/scripts/pcf.py tree 9.2 --depth 2 [--ids]        # outline a subtree; no ref = everything
python <skill-dir>/scripts/pcf.py search "chase overdue invoices" --level 2,3 [--cat 9] [--scope 9.2] [-n 15] [--json]
python <skill-dir>/scripts/pcf.py validate model.bpmn model.analysis.json deck.md [-v]   # each tag is checked against the framework its label names
python <skill-dir>/scripts/pcf.py rollup map.csv --level 2 [--scope 9] [--format json]
python <skill-dir>/scripts/pcf.py export 9.2 7.3 --register --max-level 4 -o register.xlsx   # also --format csv|md; --actions (Pearson-style action list), --rad (Concentra-style roles)
python <skill-dir>/scripts/pcf.py sipoc 9.2.4 -o sipoc.md                                  # SIPOC skeleton (.md or .xlsx): PCF children as candidate steps
python <skill-dir>/scripts/pcf.py landscape --png -o landscape.svg [--theme slate]        # L1/L2 map; --theme slate uses the slate palette
python <skill-dir>/scripts/pcf.py landscape --cat 9 --level 3 --png -o finance.svg         # one category in detail
python <skill-dir>/scripts/pcf.py diff apqc-pcf-cross-industry@8.0 <other-id>@<ver> --csv crosswalk.csv
python <skill-dir>/scripts/pcf.py bases "private hospital group with clinics"               # short-list the best starting framework (clear / ambiguous / weak)
python <skill-dir>/scripts/pcf.py compare-all                                              # every framework against cross-industry, joined on ID
python <skill-dir>/scripts/pcf.py delta utilities --level 2,3 [--removed]                  # what an industry edition adds to (or drops from) the base
python <skill-dir>/scripts/pcf.py check <framework>                                        # integrity and style checks (orphans, placeholders, local-ID rules)
python <skill-dir>/scripts/pcf.py scaffold --base banking --geography "Singapore" -o spec.json   # build spec template (placeholders are refused)
python <skill-dir>/scripts/pcf.py build spec.json [-o pcf_custom] [--register]            # derive a NEW framework: exclude, rename, define, tag, add, move, graft
python <skill-dir>/scripts/build_explorer.py --framework NAME --org "Client" [--scale scale.json] -o explorer.html   # hyperlinked maturity explorer: one self-contained HTML file
python <skill-dir>/scripts/smoke_test_explorer.py --framework NAME                        # browser check of the explorer (needs playwright)
python <skill-dir>/scripts/pcf.py tenets [governance|1-7] [--check]                         # Seven Tenets aligned to PCF nodes
python <skill-dir>/scripts/pcf.py gloss "accruals" | --search "words" | --refs | --pcf 9.2.4    # OSB glossary; PCF links crosswalked to loaded version
```
`search` is a candidate generator, not an oracle: it ranks name matches (with business synonyms such as AP, AR, onboarding, incident, vendor). Run two or three phrasings, then read the siblings with `tree` before choosing. If it returns nothing useful, try PCF-style verbs (manage, define, develop, establish, process, perform) and nouns.

Write landscape, export and register files to the folder the user names, or to `./outputs/` in the working directory if they name none, then give them to the user by whatever means the platform offers (attach, upload, show the path). Say where each file is.

## Classification in brief
Full procedure and the cross-category boundary table are in `references/classification-method.md`. In short: describe the process in plain words; search with several phrasings; read the neighbourhood with `tree --depth 2`; resolve competing categories with the boundary rules (payroll 7.5.4 vs 9.5, compliance 8.3.6 / 9.8 / 11.2 / 12.4.4, quality 4.1.8 / 4.3.3 / 13.3, and so on); pick the level; record primary and secondary mappings with confidence and rationale; validate.

Present results as a table: Item | PCF reference (`number [ID] name`) | Level | Confidence | Why | Alternatives rejected. For several items, offer the mapping as CSV or a register workbook as well.

## Explaining the PCF (core facts, verified against the v8.0 PDF)
- A taxonomy of cross-functional business processes from APQC (a nonprofit), created in 1992 with 80+ organisations, built so organisations can compare processes objectively, in any industry. An open standard, free to use with attribution.
- Five levels: Category (1) > Process group (2) > Process (3) > Activity (4) > Task (5). v8.0 has 13 / 74 / 362 / 1,357 / 215 elements.
- 13 categories: operating processes 1-6 (Vision and Strategy; Products and Services; Market and Sell; Supply Chain for Physical Products; Deliver Services; Customer Service) and management and support services 7-13 (Human Resources; IT; Financial Resources; Assets; Enterprise Risk, Compliance, Remediation and Resiliency; External Relationships; Business Capabilities).
- Each element has a hierarchical number (11.1.3.3.1) and a 5-digit ID (18129); the ID tracks the concept across versions.
- It is the basis of APQC's Open Standards Benchmarking database; measures are a separate APQC download. APQC publishes industry editions (18 are loaded): the v8.0 ones keep all cross-industry IDs and add 26 to 139 sector elements inside the standard categories; older ones also rename or re-cut categories.
- It tells you what to call a process and where it sits, not how it runs. Pair it with BPMN for the how.
- APQC's practice model, the Seven Tenets of Process Management, has seven parts around "performance results": strategic alignment, governance (ranked most important by APQC), change management, process models, process performance, process improvement, and tools and technology. Their activities line up with PCF 13.1 (Manage business processes) and 13.4 (Manage change).
- APQC's 2026 survey (156 practitioners) reports process management (94%) and continuous improvement (89%) as top focus areas, defining and mapping end-to-end processes as the leading process management challenge (31%), and culture, not technology, as the hardest problem.

## Using it with BPMN (summary; details in `references/bpmn-integration.md`)
Level 1-2 are the landscape (outside BPMN); Level 3 is normally one BPMN process; Level 4 becomes sub-process, call activity or key task; Level 5 becomes tasks. Tag in `<documentation>` as `APQC PCF v8.0 9.2.2 [10743] Invoice customer`, record `hierarchy_id` and `pcf_id` in the analysis sidecar, never in element ids, and run `pcf.py validate` before delivery. Use the client's wording for element names and the PCF wording in the tag. Use PCF children as a checklist of candidate sub-processes, marked inferred until confirmed.

## Limits to state when relevant
- Loaded editions differ in age (v8.0 to Telecom 2008); no geography-specific edition is loaded; other sectors may exist at apqc.org.
- Names and IDs for the PCF; definitions only through the NACE edition (v7.2.1-era wording) and no APQC measures. The glossary defines benchmarking terms, not PCF elements. Practice material is from a few APQC decks; linked member-only content is not available.
- The IT services framework is an unreviewed draft; the Maturity Explorer works as a standalone HTML file (ratings kept in the browser, CSV export and import), its optional live-shared store exists only on platforms that provide one and was tested only against a simulated runtime, and its default scale is a placeholder.
- Classification and framework building are judgement supported by tools: `validate` and `check` prove references and hygiene, not that a mapping or a new element is right.
- Source quirks are flagged on the nodes (`pcf.py show`) and explained in `references/source-quirks.md`, including every correction applied to the industry editions.
