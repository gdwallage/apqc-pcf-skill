# Using the PCF together with the BPMN skill (and neighbours)

The PCF answers **what is this process called, and where does it sit in a standard taxonomy**. BPMN answers **how does it flow**. Use them together, never as substitutes. The BPMN skill already reserves a place for this (its `references/hierarchy-and-levels.md` and `references/extensions/process-hierarchy-apqc.md`); this skill supplies the cached framework data, validator and roll-up those files ask for.

## Contents
1. Level mapping
2. Reference tags and the analysis sidecar
3. The jump-start workflow
4. Using PCF children as a skeleton (carefully)
5. Naming
6. Coverage and roll-up
7. Neighbouring skills (TOGAF, ArchiMate, decks, reports)
8. Honouring the BPMN skill's refresh protocol
9. Process ownership and end-to-end maps (practice layer)
10. SIPOC before BPMN
11. Evidence from adoption case studies

## 1. Level mapping
| PCF level | BPMN construct | Notes |
|---|---|---|
| 1 Category, 2 Process group | Outside BPMN: process landscape / map; optionally a conversation or overview diagram | `pcf.py landscape` draws it |
| 3 Process | One BPMN **process** (or collaboration) = one diagram | Default home of a diagram. Not every Level 3 needs one |
| 4 Activity | Sub-process, call activity, or key task | Use call activity when another team owns and reuses it |
| 5 Task | Task (or step inside an expanded sub-process) | Only where the PCF branch goes this deep |

Keep one PCF level per diagram, the same discipline the BPMN skill applies to its own levels. If a client's process is bigger than one Level 3 node, split it into one BPMN process per node and link them with call activities.

## 2. Reference tags and the analysis sidecar
**Tag format** (one line per mapped node; version always present):

`APQC PCF v8.0 9.2.2 [10743] Invoice customer`

- **Other frameworks carry their label:** `APQC PCF Banking v8.0 9.2.4 [10745] Manage and process collections`, `APQC PCF Petroleum Upstream v7.2.2 3.3.2.6 [13033] Characterize reservoir`; a framework you built uses an honest prefix: `Derived PCF my-sector-uk v0.1 14.1 [LOC-MS-0002] Plan maintenance campaigns`. `pcf.py show` (with `--framework`) prints the right tag. `pcf.py validate` resolves each tag's label to its own framework, so one pack can mix frameworks.
- In BPMN XML: put it in `<documentation>` of the process, sub-process or task, optionally prefixed `Hierarchy: `. The validator reads both forms.
- **Never** put PCF numbers in BPMN element ids (tools may rewrite ids, and numbers change between versions).
- Sidecar, following the BPMN skill's `extensions/README.md` contract (all keys optional; for a non-default framework add `"pcf_framework": "banking"` next to `pcf_version`, or `"framework"` inside `framework_versions.apqc_pcf`):

```json
{
  "model": "order-to-cash.bpmn",
  "framework_versions": {"apqc_pcf": {"version": "8.0", "retrieved": "2026-11-03",
      "source": "APQC PCF Cross-Industry v8.0 PDF K016809 (user-supplied)"}},
  "elements": {
    "Process_O2C":   {"hierarchy_id": "9.2.2", "pcf_id": "10743", "pcf_version": "8.0", "pcf_role": "primary"},
    "SubProcess_Chase": {"hierarchy_id": "9.2.4", "pcf_id": "10745", "pcf_role": "primary"},
    "SubProcess_Disputes": {"hierarchy_id": "9.2.5", "pcf_id": "10746", "pcf_role": "secondary"}
  }
}
```
Use `hierarchy_id` for the number (the BPMN contract's key) and `pcf_id` for the stable ID. Then run:

`python scripts/pcf.py validate order-to-cash.bpmn order-to-cash.analysis.json`

Exit code 1 means a wrong number/ID pair or a nonexistent reference. Warnings (name differs; tagged with another version) need a human look but are not failures. Fix errors before delivering, and say in the hand-over note what was validated: that references exist and are consistent with v8.0. Validation proves the reference is real; it cannot prove the process belongs there. That is the classification judgement.

## 3. The jump-start workflow
1. **Landscape.** `pcf.py landscape --png` (all of L1/L2) or `--cat N --level 3` (one category). Use it to agree scope with the client.
2. **Select Level 3 processes** in scope with the classification method (`classification-method.md`).
   **Scope each one with a SIPOC** (`pcf.py sipoc <ref>`; method in `sipoc.md`): boundaries, suppliers, customers, inputs, outputs and KPIs, filled in with the people who run the process, then validated. Its start/stop boundary and its suppliers and customers become the BPMN start/end events and participants; the mapping table is in `sipoc.md` section 7.
3. **Register.** `pcf.py export 9.2 --register --max-level 4 -o register.xlsx` produces a process register with PCF number, ID, level, the five-level path, and blank columns for owner, organisation name, BPMN file, status, maturity, notes.
4. **Model** each selected Level 3 process with the BPMN skill (evidence ledger first). Tag the result.
5. **Validate** tags (`pcf.py validate`), then **roll up** (`pcf.py rollup map.csv --level 2`) to show what is modelled, what is not, and where mapping is missing.
6. Present with the attribution text (see `pcf-fundamentals.md` section 5).

## 4. Using PCF children as a skeleton (carefully)
Children of a Level 3 node make a useful **checklist of candidate sub-processes and activities** before interviewing: `pcf.py tree 9.2.4 --depth 2`. But:
- The PCF does not claim a sequence. Do not turn numeric order into sequence flows; take flow, gateways, events and exceptions from the evidence.
- Mark skeleton-derived elements as **inferred** in the BPMN evidence ledger until the client confirms them. A PCF child the client does not perform is a finding ("not performed here" or "performed elsewhere"), not a modelling error.
- Client activities with no PCF child are normal (the PCF is generic). Keep them; map to the parent.

## 5. Naming
- Element names in BPMN: the **client's wording** (verb + object), because the diagram has to be read by their people.
- PCF wording lives in the tag. If the client has no standard names, the PCF name is a sound default for process and sub-process names; say you used it.
- Preserve source typos only in the dataset's `name` field; use `name_clean` in deliverables (see `source-quirks.md`).

## 6. Coverage and roll-up
Mapping file (CSV, JSON or XLSX) with an item column and a `pcf` column (multiple refs separated by `;`):

```
item,pcf
Order to cash,9.2.2; 9.2.3; 9.2.4
Hire to retire,7.2; 7.3; 7.5.4
```
`pcf.py rollup map.csv --level 2 --scope 9` lists every Level 2 group under category 9 with the items mapped to it, and reports unusable references. Counts use primary and secondary mappings alike; if you need primary-only, supply only primaries.

## 7. Neighbouring skills
- **ArchiMate / TOGAF**: PCF Level 1-3 can seed a business-process layer or help name a value-stream or capability view. PCF items are verb-noun processes; a capability map needs noun-form names (for example *Collections management*), and the view must say it is derived from the PCF, not published by APQC. Hand the validated process list to the `archimate` or `togaf-10` skills.
- **Decks and reports**: use your preferred presentation or document builder for decks and Word reports. Put the PCF attribution in the footer/appendix; embed `landscape` PNGs as figures.
- **Lean / Six Sigma / value-stream work**: model first (BPMN skill), then use the PCF ids in the sidecar so improvement findings roll up by PCF group.

## 8. Honouring the BPMN skill's refresh protocol
That protocol (in `extensions/process-hierarchy-apqc.md`) says: record framework, version, retrieval date and source in the sidecar; do not reconstruct numbering from memory; ask the user for the file when the framework sits behind a download form; use the organisation's own hierarchy as master where one exists; re-check when the version is more than 12 months old.
- This skill complies by loading numbering only from the user-supplied PDF (Version 8.0, February 2026) and recording its hash in `data/*.json`.
- **Version check:** if the date is more than 12 months after the dataset's `published` field, or the user mentions a newer release, search the web for the current PCF version and ask the user for the new file; ingest it with `scripts/ingest_pcf_pdf.py`; keep the old dataset registered so old models still validate against the version they were tagged with.
- The BPMN skill's training-memory list of 13 categories matches the loaded v8.0 names in substance, but its wording differs in places (for example category 4 is "Manage Supply Chain for Physical Products" in v8.0). Always use the dataset, not that list.

## 9. Process ownership and end-to-end maps (practice layer)
- APQC's governance tenet (the one it ranks most important) includes assigning process owners (PCF 13.1.1.3). Before delivering a BPMN pack, record a named owner per Level 3 process in the register (`--register` adds a *Process owner* column). APQC's high performers shift from "the process team owns the process" to "the business owns the process"; word your hand-over accordingly.
- Defining and mapping end-to-end processes is the most-cited process management challenge in APQC's 2026 survey. For end-to-end flows, model one BPMN process per Level 3 node and connect them with call activities, or a conversation diagram, as in section 1; `classification-method.md` section 5 gives the starting node map. APQC's own end-to-end maps (member content) can be used as a reference if the client has access.
- Details of the tenets, survey findings and resources: `process-management-practice.md`.

## 10. SIPOC before BPMN
A SIPOC is the cheapest way to agree boundary, suppliers, customers and measures before drawing. Run it at Level 3 (steps from Level 4 children, up to 7), then model with the BPMN skill. Do not treat the SIPOC as the process model: it records context, not flow. SIPOC cells carry the same evidence status as the BPMN ledger (stated, observed, inferred, assumed). Mapping of every SIPOC element to a BPMN construct: `sipoc.md` section 7.

## 11. Evidence from adoption case studies
Three APQC case studies (`case-studies.md`) show the pattern this skill follows: agree the PCF section with the sponsor, work top-down in a workshop, map every action, role or process to a PCF number with a named owner, then produce agreed process maps (Pearson, Atmos Energy's Visio-based design document) and review the taxonomy on a schedule (Concentra, six-monthly). `pcf.py export --register --actions` produces the Pearson-style action list; `--rad` adds Concentra-style roles. APQC's 2026 article stresses hand-offs between teams: show them in the BPMN swim lanes and in the SIPOC.
