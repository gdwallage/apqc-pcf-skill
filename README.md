# APQC Process Classification Framework (PCF) Skill & Toolkit

> **Author & Owner:** Gary Wallage · **Licence:** Proprietary — All Rights Reserved ([`LICENSE`](LICENSE)). Viewing and evaluation only; licensed use by Gary Wallage only.

A skill that gives an AI assistant working command of the **APQC Process Classification Framework (PCF)**: what it is, how it is numbered, where every element sits, and how to use it to start process work. All numbers, IDs and names are read from cached datasets by a script, never recalled from memory.

```mermaid
flowchart LR
    DATA["20 Cached PCF Frameworks\nCross-Industry v8.0 + 18 Industry\n+ NACE Definitions + OSB Glossary"] --> CLI["scripts/pcf.py\nsearch · tree · show · choose\nvalidate · diff · rollup · build"]
    CLI --> REG["Registers & SIPOCs\n(.xlsx / .csv / .md)"]
    CLI --> MAP["Process Landscapes\n(SVG / PNG)"]
    CLI --> EXP["build_explorer.py\nInteractive HTML\nMaturity Explorer"]
    CLI --> CUST["Custom Framework Builder\n(scaffold · build · check)"]
```

This README is the full description of the skill and its use. `SKILL.md` is the short, machine-facing version the assistant loads; this file is for people.

Contents: 1 What is in the package · 2 What it can do · 3 What it cannot do · 4 How to use it · 5 Operating rules · 6 Command reference · 7 Portability · 8 Licence and attribution · 9 Maintenance · 10 Troubleshooting · 11 Verification record

---

## 1. What is in the package

| Part | What it holds |
|---|---|
| `SKILL.md` | Frontmatter (`name`, `description`), the mode table, 22 operating rules, commands, portability notes |
| `data/` | 20 framework datasets (`pcf_*.json`), a registry (`frameworks.json`), settings (`config.json`), the Seven Tenets mapping, the OSB glossary (973 terms) |
| `scripts/` | `pcf.py` (all lookups and outputs), `build_explorer.py`, two PDF ingesters, `smoke_test_explorer.py` |
| `references/` | 14 method notes: fundamentals, classification method, BPMN integration, SIPOC, framework building, industry editions, source quirks, case studies, practice, and others |
| `assets/` | The Maturity Explorer HTML template |

**Frameworks loaded (20):**
- Cross-Industry v8.0 (February 2026): 13 categories, 74 process groups, 362 processes, 1,357 activities, 215 tasks (2,021 elements).
- 18 APQC industry editions. v8.0: Utilities, Banking, Consumer Products, Consumer Electronics. v7.2.2: Upstream Petroleum, Downstream Petroleum, Property and Casualty Insurance, Life Sciences, Broadcasting, Automotive, Airline, Aerospace and Defense. v7.2.1: Retail, Health Insurance Payor, Healthcare Provider, Education, City Government. Telecommunications v5.0.2.
- NACE Corrosion edition v1.1.1, which is the only source of element definitions.

**Also loaded:** APQC's Seven Tenets of Process Management mapped to PCF nodes, the OSB benchmarking glossary, a SIPOC template, four APQC adoption documents (case studies, a 2026 survey summary).

---

## 2. What it can do

| You want | Mode | How |
|---|---|---|
| Understand the PCF, or explain it to a client | Explain | Core facts in `SKILL.md`; a landscape picture on request |
| Place a process, activity, system or team in the PCF | Classify | `search`, `tree`, `show`, then a table: item, reference, level, confidence, why, alternatives rejected |
| The standard breakdown of a domain | Decompose | `tree <ref> --depth N` |
| A process register, inventory or scope list | Register | `export ... --register` to xlsx, csv or md |
| A one-page map of the framework or one category | Landscape | `landscape` to SVG, optionally PNG |
| Model a process | Map to BPMN | Classify first, then a BPMN tool or skill; tags and sidecar rules in `bpmn-integration.md` |
| Check references in a model, deck or document | Validate | `validate <files>` |
| Coverage, gaps, heat-map input | Roll up | `rollup map.csv --level 2` |
| Rate maturity and roll ratings up the hierarchy | Maturity | `build_explorer.py` builds a hyperlinked HTML page |
| Choose a framework for a sector | Industry | `bases`, `compare-all`, `delta`, `choose` |
| A framework for a sector or country APQC does not cover | Build | `scaffold`, `build`, `check`, `diff`; method in `building-frameworks.md` |
| Compare editions or frameworks | Compare | `diff`, `compare-all`, `delta` |
| Add another framework PDF | Load | `ingest_pcf_pdf.py`, `ingest_pcf_definitions.py` |
| What an element means | Define | `show` prints an ID-matched NACE definition where one exists |
| What a benchmarking term or old PCF number means | Glossary | `gloss` |
| How other organisations adopted the PCF | Cases | `case-studies.md` |
| Scope a process (suppliers, inputs, outputs, customers, KPIs) | SIPOC | `sipoc <ref>` |
| Process governance, ownership, why improvement efforts stall | Practice | `tenets`, `process-management-practice.md` |

**Framework choice comes first.** Every number and ID belongs to one framework, so before classifying, mapping, registering or rating, the assistant settles which one applies. Order of precedence: what you said; a configured default (stated and open to change); otherwise it asks you once, using `pcf.py choose`. It skips the question when the answer cannot change the result.

---

## 3. What it cannot do

- **No APQC definitions or measures.** The Cross-Industry PDF holds names, IDs and hierarchy only. The one definition source is the NACE edition (v7.2.1-era wording, possibly corrosion-specific), matched on ID and labelled as such. Otherwise an element is described from its name and place in the tree, and the assistant says so. Benchmarks and measures are a separate, member-only APQC download.
- **No member-only content.** APQC's end-to-end maps, toolkits and many linked resources are titles only. The assistant points to them and does not describe them.
- **No geography-specific edition**, and editions differ in age (v8.0 down to Telecommunications 2008). Check recency before relying on an old edition.
- **It classifies; it does not sequence.** Children are not ordered steps. Flow comes from evidence and a BPMN model.
- **It cannot prove a mapping is right.** `validate` proves a reference exists and is consistent with the loaded version. Where a process belongs is a judgement, so the assistant states confidence and the alternatives it rejected. `check` tests framework hygiene, not whether a new element is sensible.
- **It never allocates 5-digit IDs.** Only APQC issues them. Local additions get `LOC-...` IDs and are called local extensions.
- **Survey figures and case studies are not benchmarks.** APQC's 2026 percentages come from 156 practitioners in a marketing-style playbook. Case studies are single, self-reported stories. Neither is carried to a client as general evidence.
- **The glossary is not freely republishable.** Its footer says only "© 2024 APQC". Check APQC's terms before putting definitions in client deliverables or sharing the skill outside the organisation.
- **The Maturity Explorer's live shared store** exists only on a platform that provides one, and was tested only against a simulated runtime. Its default 0 to 5 scale is a placeholder: use the client's own scale when there is one. There is no audit trail, and the last write wins within a category.
- **Without a shell, it cannot run its own scripts** (section 7).

---

## 4. How to use it

### Install
- **Claude.ai / Claude apps:** upload `apqc-pcf.skill` in the skills settings. It is a zip with `apqc-pcf/` at the top level.
- **Claude Code:** unzip into `~/.claude/skills/` (all projects) or `<project>/.claude/skills/` (one project), so the file is `.../skills/apqc-pcf/SKILL.md`.
- **Other tools:** section 7.

Then start a conversation and ask in plain words. The skill triggers on APQC, PCF, process classification, taxonomy, L1/L2/L3, landscape, register, SIPOC, maturity, industry variants, "where does this process sit", and at the start of process discovery or BPMN work.

### Example requests
- "Where does 'chasing late customer payments' sit in the PCF?" Expect a table with number, ID, level, confidence, rationale and rejected alternatives, tagged `APQC PCF v8.0 9.2.4 [10745] Manage and process collections`.
- "Give me a register for finance revenue accounting to level 4 as Excel." Expect an xlsx with the APQC attribution embedded.
- "What does Banking add to the cross-industry framework at levels 2 and 3?" Expect a `delta` listing.
- "Build me a framework for water utilities in Singapore." Expect a scaffolded spec, evidence requests, then `build` and `check`.

### What you should provide
The sector (or say "generic"), the process descriptions, any client hierarchy (it becomes the master, mapped to the PCF), and, for SIPOC, the people who run the process. A SIPOC skeleton pre-fills only the PCF tag and candidate steps; suppliers, inputs, outputs, customers, requirements and KPIs must come from those people.

### Deliverables
Files are written to the folder you name, or to `./outputs/` in the working directory. Anything reproducing PCF names, numbers or structure must carry APQC's attribution (embedded by `export` and `landscape`; full text in `references/pcf-fundamentals.md` section 5 and each dataset's `meta.attribution`).

---

## 5. Operating rules (summary of the 22 in SKILL.md)

1. **Data first:** every number, ID and name comes from `pcf.py` output, never from memory.
2. **Cite with framework and edition**, number and ID, for example `APQC PCF Banking v8.0 9.2.4 [10745] ...`.
3. **Attribution is a licence condition** for any deliverable that reproduces PCF content.
4. **Definitions only where the NACE edition has them**, labelled as such. Never present the assistant's reading as APQC's definition.
5. **Classify at the evidence level:** a one-liner earns a Level 2 or 3 mapping. Never invent a Level 5.
6. **Be honest about validation:** it proves existence, not fit.
7. **Never allocate APQC IDs; never lose elements silently** when loading a PDF.
8. **Use the client's hierarchy as master** where one exists.
9. **Check recency** when a newer release is mentioned or more than 12 months have passed.
10. **Keep taxonomy and practice apart**, and attribute each (PCF v8.0 versus the Seven Tenets).
11. **Quote survey figures as what they are**, with their base; case studies as patterns, not proof.
12. **Build from evidence:** every added element needs a citation; never write law from memory.
14. **Ratings are judgements and roll-ups are arithmetic:** record evidence, do not compare scores across clients or with APQC data.

---

## 6. Command reference

All commands: `python <skill-dir>/scripts/pcf.py [--framework NAME] [--version V] <command>`. `NAME` is an id, `id@version` or a unique part of the name (`banking`, `payor`, `corrosion`). The default is Cross-Industry.

| Command | Purpose |
|---|---|
| `info` | All frameworks with sizes; provenance and hash of the selected dataset |
| `choose "<description>" [--json]` | Options for which framework applies (verdict: clear, ambiguous, weak) |
| `config [--set-default NAME\|none] [--ask on\|off] [--suggest a,b]` | Default framework and the ask-which-industry setting |
| `show 9.2.4 10743` | Breadcrumb, children, flags, tag, NACE definition where matched |
| `tree 9.2 --depth 2 [--ids]` | Outline a subtree |
| `search "phrase" --level 2,3 [--cat N] [--scope N.N] [-n 15] [--json]` | Candidate generator, not an oracle: try two or three phrasings |
| `validate FILES [-v]` | Check every tag against the framework its label names |
| `rollup map.csv --level 2 [--scope N]` | Coverage and gaps |
| `export REFS --register --max-level 4 -o out.xlsx` | Register; also `--format csv\|md`, `--actions`, `--rad` |
| `sipoc 9.2.4 -o sipoc.md` | SIPOC skeleton (`.md` or `.xlsx`) |
| `landscape [--cat N --level 3] [--png] [--theme slate] -o out.svg` | Framework map |
| `diff A@ver B@ver --csv x.csv` · `compare-all` · `delta NAME` | Compare versions and frameworks |
| `bases "<description>"` | Short-list a starting framework |
| `scaffold`, `build spec.json`, `check NAME` | Build and check a new framework |
| `tenets [governance\|1-7] [--check]` | Seven Tenets aligned to PCF nodes |
| `gloss "term"` · `--search` · `--refs` · `--pcf 9.2.4` | OSB glossary |
| `build_explorer.py --framework NAME --org "Client" [--scale scale.json] -o explorer.html` | Maturity Explorer page |

Optional packages: `openpyxl` for xlsx export, `cairosvg` for PNG landscapes, `playwright` for the explorer smoke test.

---

## 7. Portability

**Design.** The skill is a plain folder in the open Agent Skills layout: `SKILL.md` with YAML frontmatter (`name`, `description`, within the 1,024-character limit), plus `scripts/`, `data/`, `references/`, `assets/`. Nothing calls a vendor API. Platform-specific wording has been replaced with capability wording: "ask the user", "hand over a file", "web search".

**Requirements of the host platform**
1. A way to load the folder, or to paste `SKILL.md` into the assistant's instructions.
2. A shell and Python 3.8 or later. The core scripts use only the standard library.
3. Read access to the skill folder. Nothing is written into it. Settings and built frameworks go to `./pcf_custom/` in the working directory, or `$PCF_CUSTOM_DIR`.
4. Optional: a web search tool, a browser to open the explorer.

**Loading it**
- **Platforms that support Agent Skills folders:** copy `apqc-pcf/` into that tool's skills folder (see its documentation for the location).
- **Tools that read an instructions file** (such as `AGENTS.md`, a system prompt, or custom instructions): include `AGENTS.md` from this folder, or add the line "For APQC or PCF work, read `<path>/apqc-pcf/SKILL.md` and follow it", and allow shell access to that path.
- **Chat-only platforms with no shell:** the scripts cannot run, so rule 1 (data first) cannot be met. Do not let the assistant answer from memory. Run the commands yourself and paste the output, or upload the relevant `data/pcf_*.json` and ask for work from that file only.

**Environment variables**

| Variable | Effect |
|---|---|
| `PCF_CUSTOM_DIR` | Where settings and derived frameworks are read and written. Set it when the working directory changes between runs or the skill folder is read-only. |
| `PCF_FRAMEWORK` | Default framework |
| `PCF_ASK_FRAMEWORK` | `1`/`0`: ask which industry applies, or not |

**Platform-specific, optional:** live shared ratings in the Maturity Explorer, which exist only where the host offers a shared store. Elsewhere the page works as a standalone HTML file with browser-kept ratings and CSV export and import.

**Changes made for portability (this release)**
- Removed hard-coded `/mnt/user-data/outputs/` and `present_files`; outputs go to a named folder or `./outputs/`.
- Replaced the `ask_user_input`, `web_search` and Artifact-tool references with capability wording in `SKILL.md`, `references/bpmn-integration.md`, `references/maturity-explorer.md` and `scripts/build_explorer.py`.
- Added a Portability section to `SKILL.md`, this README and `AGENTS.md`.
- Scripts, data and frameworks are unchanged.

**Not tested:** I ran the scripts in a clean directory using the standard library only. I have not run the skill inside other vendors' assistants, so loading steps for them are the general approach above, not verified procedures.

---

## 8. Licence and attribution

- **Copyright © 2026 Gary Wallage. All Rights Reserved.** All skill definitions, Python scripts, Maturity Explorer tooling, and method notes in this repository are **proprietary** and **not open-source or freeware**. Publication on GitHub is for viewing and evaluation only; any operational, commercial, organisational, or derivative use requires an express written licence from **Gary Wallage**. See [`LICENSE`](LICENSE) for full terms.
- PCF names, numbers and structure are APQC's, an open standard free to use with attribution. Any deliverable reproducing them carries APQC's attribution text.
- Derived frameworks carry the derivative notice and are not APQC's. Do not quote APQC benchmarks against them.
- Case studies and the OSB Glossary ("© 2024 APQC") remain subject to APQC's applicable terms of use.

---

## 9. Maintenance

- **Newer PCF release:** obtain the file from APQC, then `ingest_pcf_pdf.py` (hierarchy) or `ingest_pcf_definitions.py` (definitions). Duplicate numbers stop the load until you decide with an explicit `--fix`; every correction is recorded in `references/source-quirks.md`. Keep the older version registered so old models still validate.
- **Custom frameworks:** edit your JSON build spec and rebuild with `pcf.py build`, then validate with `pcf.py check <id>`.
- **Settings:** `pcf.py config --ask off` silences the framework question; `--set-default NAME` fixes a default.

---

## 10. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `info` does not list 20 frameworks | Wrong path or incomplete copy. Re-extract the package; do not continue |
| "no framework chosen" note on every command | Expected until you pass `--framework`, set a default, or run `config --ask off` |
| `config` or `build` fails with a permission error | Skill folder or working directory is read-only. Set `PCF_CUSTOM_DIR` to a writable folder |
| A derived framework is not found | Run from the folder that contains `pcf_custom/`, or set `PCF_CUSTOM_DIR` to it |
| `ModuleNotFoundError: openpyxl` / `cairosvg` | Only needed for xlsx export and PNG landscapes: `pip install openpyxl cairosvg` |
| Explorer status says "kept on this device only" | No shared store on this platform. Export CSV to keep or share ratings |
| A cited number looks wrong for the client | Numbers belong to one framework edition. Confirm which framework was used |

---

## 11. Verification record (26 November 2026)

Run from an empty working directory with `PCF_CUSTOM_DIR` set and no skill-specific environment: `info` (20 frameworks), `search`, `show` (with NACE definition), `choose`, `export --register`, `sipoc`, `landscape`, `build_explorer.py` (Banking, 2,139 items), and `gloss`. `cairosvg` was not installed in the test environment, so PNG output was not exercised.
